#!/usr/bin/env python3
"""Check an app's marketing web page for the web -> app signals ASO cares about.
Pure standard library, no JavaScript: it sees what a crawler or an LLM fetcher
sees in the server-rendered HTML.

  web_check.py https://example.com            # human-readable report
  web_check.py https://example.com --json     # machine-readable
  web_check.py https://example.com --html-file site/index.html   # parse a local file, still probe .well-known
  web_check.py https://example.com --no-wellknown

Reports:
  - <title> and every <h1> (a brand + category H1 helps web and AI search)
  - the Smart App Banner meta tag  <meta name="apple-itunes-app" content="app-id=..., app-argument=...">
  - JSON-LD blocks: every @type (including @graph and nested), MobileApplication /
    SoftwareApplication entities, aggregateRating, parse errors
  - App Store / Google Play badge links and their attribution params
    (App Store: pt, ct, ppid, mt; Play: referrer, utm_*)
  - FAQ presence (FAQPage JSON-LD, an "FAQ"/"Frequently asked" heading, question-style headings, <details>)
  - /.well-known/apple-app-site-association and /.well-known/assetlinks.json:
    status, every redirect hop, final URL, Content-Type, JSON validity and the
    app IDs / package names they declare. Apple's CDN fetches the AASA file
    without following redirects, and both files must be served as JSON.

See references/offstore-ai-discovery.md section 2 and references/fix-recipes.md
sections 3-4 for what each signal should look like.

Exit codes: 0 report produced (even with issues), 2 the page could not be fetched.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import USER_AGENT  # noqa: E402

MAX_BYTES = 3_000_000
MAX_REDIRECTS = 10

APP_ENTITY_TYPES = {"MobileApplication", "SoftwareApplication", "WebApplication", "VideoGame"}
APPSTORE_HOSTS = ("apps.apple.com", "itunes.apple.com")
PLAY_HOSTS = ("play.google.com",)
APPSTORE_PARAMS = ("pt", "ct", "ppid", "mt")
QUESTION_RE = re.compile(r"^\s*(how|what|why|is|are|can|does|do|will|which|where|who|when)\b.*\?\s*$", re.I)
FAQ_HEADING_RE = re.compile(r"\b(faq|faqs|frequently asked|questions)\b", re.I)


# ----------------------------------------------------------------------------- fetching

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None  # surface 3xx as HTTPError so every hop is recorded


def fetch(url: str, timeout: int = 20, max_redirects: int = MAX_REDIRECTS, opener=None) -> Dict:
    """GET url, following redirects by hand. Returns
    {url, final_url, status, redirects:[{status, from, to}], content_type, body(bytes), error}."""
    opener = opener or urllib.request.build_opener(_NoRedirect)
    res = {"url": url, "final_url": url, "status": None, "redirects": [], "content_type": None,
           "body": b"", "error": None}
    current = url
    for _ in range(max_redirects + 1):
        req = urllib.request.Request(current, headers={"User-Agent": USER_AGENT,
                                                       "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})
        try:
            resp = opener.open(req, timeout=timeout)
            status, headers, body = resp.getcode(), resp.headers, resp.read(MAX_BYTES)
        except urllib.error.HTTPError as e:
            status, headers = e.code, e.headers
            try:
                body = e.read(MAX_BYTES)
            except Exception:  # pragma: no cover - defensive
                body = b""
        except Exception as e:  # URLError, timeout, ssl, ...
            res["error"] = f"{type(e).__name__}: {getattr(e, 'reason', e)}"
            res["final_url"] = current
            return res
        res["status"], res["final_url"] = status, current
        res["content_type"] = headers.get("Content-Type") if headers else None
        if status in (301, 302, 303, 307, 308) and headers and headers.get("Location"):
            nxt = urllib.parse.urljoin(current, headers.get("Location"))
            res["redirects"].append({"status": status, "from": current, "to": nxt})
            current = nxt
            continue
        res["body"] = body or b""
        return res
    res["error"] = f"more than {max_redirects} redirects"
    return res


def decode(body: bytes, content_type: Optional[str]) -> str:
    charset = "utf-8"
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    if m:
        charset = m.group(1)
    try:
        return body.decode(charset, errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


# ----------------------------------------------------------------------------- HTML parsing

class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.h1: List[str] = []
        self.headings: List[str] = []
        self.meta: List[Dict[str, str]] = []
        self.links: List[Dict[str, str]] = []
        self.ld_blocks: List[str] = []
        self.details = 0
        self._stack: List[str] = []
        self._buf: Optional[List[str]] = None
        self._buf_tag: Optional[str] = None
        self._link: Optional[Dict[str, str]] = None
        self._in_ld = False
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "meta":
            self.meta.append(a)
        elif tag == "script" and a.get("type", "").strip().lower() == "application/ld+json":
            self._in_ld, self._buf = True, []
        elif tag == "title":
            self._in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "summary", "dt", "button"):
            self._buf, self._buf_tag = [], tag
        elif tag == "a" and a.get("href"):
            self._link = {"href": a["href"], "text": ""}
        elif tag == "details":
            self.details += 1
        if tag == "img" and self._link is not None and a.get("alt"):
            self._link["text"] += " " + a["alt"]

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self.ld_blocks.append("".join(self._buf or []))
            self._in_ld, self._buf = False, None
        elif tag == "title":
            self._in_title = False
        elif tag == self._buf_tag and self._buf is not None:
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if tag == "h1":
                self.h1.append(text)
            if text:
                self.headings.append(text)
            self._buf, self._buf_tag = None, None
        elif tag == "a" and self._link is not None:
            self._link["text"] = re.sub(r"\s+", " ", self._link["text"]).strip()
            self.links.append(self._link)
            self._link = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._buf is not None:
            self._buf.append(data)
        if self._link is not None:
            self._link["text"] += data


def _walk_ld(node, out: List[Dict]):
    if isinstance(node, list):
        for n in node:
            _walk_ld(n, out)
    elif isinstance(node, dict):
        out.append(node)
        for k, v in node.items():
            if isinstance(v, (dict, list)) and k != "@context":
                _walk_ld(v, out)


def _types(node: Dict) -> List[str]:
    t = node.get("@type")
    if isinstance(t, list):
        return [str(x) for x in t]
    return [str(t)] if t else []


def parse_json_ld(blocks: List[str]) -> Dict:
    types: List[str] = []
    errors: List[str] = []
    apps: List[Dict] = []
    ratings: List[Dict] = []
    faq_page = False
    for i, raw in enumerate(blocks):
        txt = raw.strip()
        if not txt:
            continue
        try:
            data = json.loads(txt)
        except ValueError as e:
            errors.append(f"block {i + 1}: {e}")
            continue
        nodes: List[Dict] = []
        _walk_ld(data, nodes)
        for n in nodes:
            ts = _types(n)
            types.extend(ts)
            if "FAQPage" in ts:
                faq_page = True
            if set(ts) & APP_ENTITY_TYPES:
                ar = n.get("aggregateRating") if isinstance(n.get("aggregateRating"), dict) else None
                apps.append({
                    "type": ts, "name": n.get("name"), "operatingSystem": n.get("operatingSystem"),
                    "applicationCategory": n.get("applicationCategory"),
                    "has_offers": bool(n.get("offers")),
                    "aggregateRating": ({"ratingValue": ar.get("ratingValue"), "ratingCount": ar.get("ratingCount"),
                                         "reviewCount": ar.get("reviewCount")} if ar else None),
                    "downloadUrl": n.get("downloadUrl"), "sameAs": n.get("sameAs"),
                })
            if "AggregateRating" in ts:
                ratings.append({"ratingValue": n.get("ratingValue"), "ratingCount": n.get("ratingCount"),
                                "reviewCount": n.get("reviewCount")})
    return {"blocks": len([b for b in blocks if b.strip()]), "types": sorted(set(types)),
            "parse_errors": errors, "app_entities": apps, "aggregate_ratings": ratings, "faq_page": faq_page}


def classify_store_link(href: str) -> Optional[Dict]:
    try:
        u = urllib.parse.urlsplit(href)
    except ValueError:
        return None
    host = (u.hostname or "").lower()
    q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query, keep_blank_values=True).items()}
    if u.scheme in ("itms-apps", "itms-appss") or any(host == h or host.endswith("." + h) for h in APPSTORE_HOSTS):
        m = re.search(r"/id(\d+)", u.path)
        params = {k: q[k] for k in APPSTORE_PARAMS if k in q}
        return {"store": "app_store", "url": href, "app_id": m.group(1) if m else None, "params": params,
                "has_attribution": bool({"pt", "ct"} & set(params)) or "ppid" in params}
    if u.scheme == "market" or any(host == h or host.endswith("." + h) for h in PLAY_HOSTS):
        params = {k: v for k, v in q.items() if k == "referrer" or k.startswith("utm_")}
        return {"store": "google_play", "url": href, "package": q.get("id"), "params": params,
                "has_attribution": bool(params)}
    return None


def parse_banner(content: str) -> Dict:
    out = {"present": True, "content": content, "app_id": None, "app_argument": None}
    for part in content.split(","):
        k, _, v = part.partition("=")
        k = k.strip().lower()
        if k == "app-id":
            out["app_id"] = v.strip()
        elif k == "app-argument":
            out["app_argument"] = v.strip()
    return out


def analyze_html(html: str, base_url: str = "") -> Dict:
    p = _PageParser()
    try:
        p.feed(html)
        p.close()
    except Exception as e:  # pragma: no cover - HTMLParser is lenient
        return {"error": f"HTML parse failed: {e}"}
    meta = {}
    for m in p.meta:
        key = (m.get("name") or m.get("property") or "").lower()
        if key and key not in meta:
            meta[key] = m.get("content", "")
    banner = parse_banner(meta["apple-itunes-app"]) if "apple-itunes-app" in meta else {"present": False}
    ld = parse_json_ld(p.ld_blocks)
    links, seen = [], set()
    for l in p.links:
        href = urllib.parse.urljoin(base_url, l["href"]) if base_url else l["href"]
        info = classify_store_link(href)
        if info and href not in seen:
            seen.add(href)
            info["text"] = l["text"][:80]
            links.append(info)
    questions = [h for h in p.headings if QUESTION_RE.match(h)]
    faq_heading = any(FAQ_HEADING_RE.search(h) for h in p.headings)
    return {
        "title": re.sub(r"\s+", " ", p.title).strip(),
        "h1": p.h1,
        "meta_description": meta.get("description"),
        "og": {k: v for k, v in meta.items() if k.startswith("og:")},
        "smart_app_banner": banner,
        "google_play_app_meta": meta.get("google-play-app"),
        "json_ld": ld,
        "store_links": links,
        "faq": {"faq_page_jsonld": ld["faq_page"], "faq_heading": faq_heading,
                "question_headings": len(questions), "details_elements": p.details,
                "present": ld["faq_page"] or faq_heading or len(questions) >= 2},
    }


# ----------------------------------------------------------------------------- .well-known

def _wk_parse(kind: str, text: str) -> Dict:
    out: Dict = {"json_valid": False}
    try:
        data = json.loads(text)
    except ValueError as e:
        out["json_error"] = str(e)[:120]
        return out
    out["json_valid"] = True
    if kind == "aasa":
        ids: List[str] = []
        al = data.get("applinks", {}) if isinstance(data, dict) else {}
        for d in al.get("details", []) or []:
            if isinstance(d, dict):
                ids.extend(d.get("appIDs") or ([d["appID"]] if d.get("appID") else []))
        out["app_ids"] = ids
        out["has_applinks"] = bool(al)
        out["has_webcredentials"] = isinstance(data, dict) and "webcredentials" in data
    else:
        pkgs, fps = [], 0
        for st in data if isinstance(data, list) else []:
            t = st.get("target", {}) if isinstance(st, dict) else {}
            if t.get("package_name"):
                pkgs.append(t["package_name"])
            fps += len(t.get("sha256_cert_fingerprints") or [])
        out["packages"] = pkgs
        out["fingerprints"] = fps
    return out


def check_wellknown_result(kind: str, r: Dict) -> Dict:
    """Turn a fetch() result for an AASA/assetlinks URL into a report with issues."""
    rep = {"url": r["url"], "status": r["status"], "final_url": r["final_url"],
           "redirects": r["redirects"], "content_type": r["content_type"], "error": r["error"], "issues": []}
    if r["error"]:
        rep["issues"].append(f"fetch failed: {r['error']} (blocked host? record an info finding)")
        return rep
    if r["redirects"]:
        msg = f"{len(r['redirects'])} redirect(s)"
        if kind == "aasa":
            msg += "; Apple's CDN does not follow redirects for apple-app-site-association: serve it directly"
        else:
            msg += "; serve assetlinks.json directly (redirects are only allowed for http->https on the same host)"
        rep["issues"].append(msg)
    if r["status"] != 200:
        rep["issues"].append(f"HTTP {r['status']} (file missing or blocked)")
        return rep
    ct = (r["content_type"] or "").split(";")[0].strip().lower()
    if ct != "application/json":
        rep["issues"].append(f"Content-Type is '{ct or 'missing'}'; serve as application/json")
    rep.update(_wk_parse(kind, decode(r["body"], r["content_type"])))
    if not rep.get("json_valid"):
        rep["issues"].append("body is not valid JSON")
    elif kind == "aasa" and not rep.get("app_ids"):
        rep["issues"].append("no applinks appIDs declared")
    elif kind == "assetlinks" and not rep.get("packages"):
        rep["issues"].append("no android_app package_name declared")
    return rep


def check_wellknown(origin: str, timeout: int = 20, fetcher=fetch) -> Dict:
    out = {}
    for kind, path in (("aasa", "/.well-known/apple-app-site-association"),
                       ("assetlinks", "/.well-known/assetlinks.json")):
        out[kind] = check_wellknown_result(kind, fetcher(origin.rstrip("/") + path, timeout=timeout))
    return out


# ----------------------------------------------------------------------------- summary

def issues_for(page: Dict) -> List[Dict]:
    """Plain checklist the offstore agent can turn into findings (severity is a suggestion)."""
    out = []

    def add(sev, check, msg):
        out.append({"severity": sev, "check": check, "message": msg})

    if not page.get("h1"):
        add("medium", "h1", "no server-rendered <h1>; add one with brand + category ('Brand: habit tracker for iPhone')")
    elif len(page["h1"]) > 1:
        add("low", "h1", f"{len(page['h1'])} <h1> elements; keep one brand + category H1")
    if not page["smart_app_banner"].get("present"):
        add("low", "smart_app_banner", "no <meta name=\"apple-itunes-app\"> Smart App Banner")
    elif not page["smart_app_banner"].get("app_id"):
        add("medium", "smart_app_banner", "apple-itunes-app meta has no app-id")
    ld = page["json_ld"]
    if ld["parse_errors"]:
        add("medium", "json_ld", f"{len(ld['parse_errors'])} JSON-LD block(s) do not parse")
    if not ld["app_entities"]:
        add("low", "json_ld", "no MobileApplication/SoftwareApplication JSON-LD")
    elif not any(a.get("aggregateRating") for a in ld["app_entities"]):
        add("info", "json_ld", "app JSON-LD has no aggregateRating (add only real, visible ratings)")
    links = page["store_links"]
    if not links:
        add("medium", "store_links", "no App Store or Google Play links found in the HTML")
    for l in links:
        if not l["has_attribution"]:
            hint = "pt/ct or ppid" if l["store"] == "app_store" else "referrer=utm_source%3D..."
            add("low", "store_links", f"{l['store']} link without attribution params ({hint}): {l['url'][:100]}")
    if not page["faq"]["present"]:
        add("low", "faq", "no FAQ section found (FAQPage JSON-LD, FAQ heading or question headings)")
    return out


def run(url: str, html: Optional[str] = None, wellknown: bool = True, timeout: int = 20, fetcher=fetch) -> Dict:
    report: Dict = {"url": url, "status": "ok", "_note": "Static HTML only (no JavaScript). Content injected "
                    "client-side is invisible here, and often to crawlers and LLM fetchers too."}
    if html is None:
        r = fetcher(url, timeout=timeout)
        report["fetch"] = {k: r[k] for k in ("status", "final_url", "redirects", "content_type", "error")}
        if r["error"] or (r["status"] or 0) >= 400:
            report["status"] = "error"
            report["error"] = r["error"] or f"HTTP {r['status']}"
            return report
        html = decode(r["body"], r["content_type"])
        base = r["final_url"]
    else:
        report["fetch"] = {"source": "local file"}
        base = url
    report["page"] = analyze_html(html, base)
    report["issues"] = issues_for(report["page"])
    if wellknown:
        u = urllib.parse.urlsplit(base)
        origin = f"{u.scheme}://{u.netloc}"
        report["well_known"] = check_wellknown(origin, timeout=timeout, fetcher=fetcher)
        for kind, rep in report["well_known"].items():
            for msg in rep["issues"]:
                sev = "info" if msg.startswith("fetch failed") else ("medium" if "redirect" in msg
                                                                     or "Content-Type" in msg else "low")
                report["issues"].append({"severity": sev, "check": kind, "message": msg})
    return report


def render_text(rep: Dict) -> str:
    if rep["status"] == "error":
        return f"web_check: {rep['url']}: {rep.get('error')}"
    p = rep["page"]
    lines = [f"URL: {rep['url']}"]
    f = rep.get("fetch", {})
    if f.get("redirects"):
        lines.append("Redirects: " + " -> ".join([f["redirects"][0]["from"]] + [r["to"] for r in f["redirects"]]))
    lines += [f"Title: {p['title'] or '-'}", f"H1: {' | '.join(p['h1']) or '(none)'}"]
    b = p["smart_app_banner"]
    lines.append("Smart App Banner: " + (f"app-id={b.get('app_id')} app-argument={b.get('app_argument')}"
                                         if b.get("present") else "(none)"))
    ld = p["json_ld"]
    lines.append(f"JSON-LD: {ld['blocks']} block(s), types: {', '.join(ld['types']) or '-'}"
                 + (f", {len(ld['parse_errors'])} parse error(s)" if ld["parse_errors"] else ""))
    for a in ld["app_entities"]:
        lines.append(f"  app: {a['name']} ({'/'.join(a['type'])}) rating: {a['aggregateRating'] or '-'}")
    lines.append(f"Store links: {len(p['store_links'])}")
    for l in p["store_links"]:
        lines.append(f"  {l['store']}: {l['url'][:110]}  params={l['params'] or '-'}")
    fq = p["faq"]
    lines.append(f"FAQ: {'yes' if fq['present'] else 'no'} (FAQPage JSON-LD={fq['faq_page_jsonld']}, "
                 f"heading={fq['faq_heading']}, question headings={fq['question_headings']})")
    for kind, w in (rep.get("well_known") or {}).items():
        lines.append(f"{kind}: HTTP {w['status']} type={w['content_type']} redirects={len(w['redirects'])}"
                     + (f" ids={w.get('app_ids') or w.get('packages')}" if w.get("json_valid") else ""))
    if rep["issues"]:
        lines.append("Issues:")
        lines += [f"  [{i['severity']}] {i['check']}: {i['message']}" for i in rep["issues"]]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="page URL (https://...)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--html-file", help="parse this local HTML instead of fetching the URL")
    ap.add_argument("--no-wellknown", action="store_true", help="skip the AASA / assetlinks probes")
    ap.add_argument("--timeout", type=int, default=20)
    a = ap.parse_args(argv)
    url = a.url if "://" in a.url else "https://" + a.url
    html = None
    if a.html_file:
        with open(a.html_file, encoding="utf-8", errors="replace") as fh:
            html = fh.read()
    rep = run(url, html=html, wellknown=not a.no_wellknown, timeout=a.timeout)
    if a.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(render_text(rep))
    return 2 if rep["status"] == "error" else 0


if __name__ == "__main__":
    sys.exit(main())
