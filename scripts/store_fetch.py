#!/usr/bin/env python3
"""Fetch public store data (no API keys needed).

iOS (Apple public endpoints)
  ios-lookup   --id 389801252 | --bundle com.example.app  [--country us]
  ios-page     --id 389801252 [--country us]                      -> subtitle from apps.apple.com
  ios-search   --term "habit tracker" [--country us] [--limit 25]   -> ranked results
  ios-reviews  --id 389801252 [--country us] [--pages 3]            -> recent reviews (RSS)
  ios-suggest  --term "habit"  [--country us]                       -> App Store autocomplete hints
  ios-top      [--country us] [--chart top-free|top-paid] [--genre 6007] [--limit 100]

Android (public Google Play web pages)
  play-details --id com.example.app [--country us] [--lang en]
  play-search  --term "habit tracker" [--country us] [--lang en]    -> ranked package ids
  play-suggest --term "habit" [--country us] [--lang en]            -> Play autocomplete

Rank check
  rank --platform ios|android --app <id|package> --terms "a,b,c" [--country us]

All commands print normalized JSON. Be polite: Apple's iTunes Search API is
rate-limited (~20 calls/minute); the script sleeps between batch calls.
Endpoints are undocumented-but-public where noted; if one changes, the script
fails loudly and the agent should fall back to WebFetch of the store page.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import emit, http_get, qs  # noqa: E402

ITUNES = "https://itunes.apple.com"
PLAY = "https://play.google.com"
SLEEP = 3.1  # stay under ~20 req/min


# ---------------------------------------------------------------------------
# iOS
# ---------------------------------------------------------------------------
def normalize_itunes(r: Dict) -> Dict:
    return {
        "platform": "ios",
        "id": r.get("trackId"),
        "bundle_id": r.get("bundleId"),
        "title": r.get("trackName"),
        "developer_name": r.get("artistName") or r.get("sellerName"),
        "description": r.get("description"),
        "whats_new": r.get("releaseNotes"),
        "version": r.get("version"),
        "current_version_release_date": r.get("currentVersionReleaseDate"),
        "release_date": r.get("releaseDate"),
        "rating": r.get("averageUserRating"),
        "rating_count": r.get("userRatingCount"),
        "rating_current_version": r.get("averageUserRatingForCurrentVersion"),
        "rating_count_current_version": r.get("userRatingCountForCurrentVersion"),
        "price": r.get("price"),
        "formatted_price": r.get("formattedPrice"),
        "genres": r.get("genres"),
        "primary_genre": r.get("primaryGenreName"),
        "genre_ids": r.get("genreIds"),
        "content_rating": r.get("trackContentRating") or r.get("contentAdvisoryRating"),
        "size_bytes": int(r["fileSizeBytes"]) if r.get("fileSizeBytes") else None,
        "min_os": r.get("minimumOsVersion"),
        "languages": r.get("languageCodesISO2A"),
        "icon": r.get("artworkUrl512") or r.get("artworkUrl100"),
        "screenshots": r.get("screenshotUrls") or [],
        "ipad_screenshots": r.get("ipadScreenshotUrls") or [],
        "url": r.get("trackViewUrl"),
        "supported_devices_count": len(r.get("supportedDevices") or []),
        "_note": "Subtitle, keyword field and promotional text are NOT exposed by the iTunes API; "
                 "read the subtitle from the product page (WebFetch apps.apple.com URL) if needed.",
    }


def ios_lookup(app_id: Optional[str] = None, bundle: Optional[str] = None, country: str = "us") -> Dict:
    params = {"country": country, "entity": "software"}
    if app_id:
        params["id"] = app_id
    elif bundle:
        params["bundleId"] = bundle
    else:
        raise SystemExit("--id or --bundle required")
    data = json.loads(http_get(f"{ITUNES}/lookup?{qs(params)}"))
    if not data.get("results"):
        raise SystemExit(f"No app found for {app_id or bundle} in {country}")
    return normalize_itunes(data["results"][0])


def ios_search(term: str, country: str = "us", limit: int = 25) -> List[Dict]:
    params = {"term": term, "country": country, "entity": "software", "limit": min(limit, 200)}
    data = json.loads(http_get(f"{ITUNES}/search?{qs(params)}"))
    out = []
    for i, r in enumerate(data.get("results", []), 1):
        n = normalize_itunes(r)
        n["rank"] = i
        out.append(n)
    return out


def ios_reviews(app_id: str, country: str = "us", pages: int = 3) -> List[Dict]:
    out = []
    for page in range(1, min(pages, 10) + 1):
        url = f"{ITUNES}/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
        try:
            feed = json.loads(http_get(url)).get("feed", {})
        except Exception as e:  # pragma: no cover - network
            if page == 1:
                raise
            print(f"stopped at page {page}: {e}", file=sys.stderr)
            break
        entries = feed.get("entry") or []
        if isinstance(entries, dict):
            entries = [entries]
        for e in entries:
            if "im:rating" not in e:
                continue  # first entry can be app metadata
            out.append({
                "id": e.get("id", {}).get("label"),
                "rating": int(e["im:rating"]["label"]),
                "title": e.get("title", {}).get("label"),
                "text": e.get("content", {}).get("label"),
                "version": e.get("im:version", {}).get("label"),
                "author": e.get("author", {}).get("name", {}).get("label"),
                "date": e.get("updated", {}).get("label"),
            })
        if not entries:
            break
        time.sleep(1)
    return out


def ios_suggest(term: str, country: str = "us") -> List[Dict]:
    """App Store search hints (undocumented). Returns plist or JSON depending on version."""
    url = (f"https://search.itunes.apple.com/WebObjects/MZSearchHints.woa/wa/hints?"
           f"{qs({'clientApplication': 'Software', 'term': term})}")
    storefronts = {"us": "143441", "gb": "143444", "ca": "143455", "au": "143460", "de": "143443",
                   "fr": "143442", "jp": "143462", "in": "143467", "br": "143503", "mx": "143468",
                   "es": "143454", "it": "143450", "kr": "143466", "cn": "143465", "ru": "143469"}
    sf = storefronts.get(country.lower(), "143441")
    body = http_get(url, headers={"X-Apple-Store-Front": f"{sf},29"})
    return parse_ios_hints(body)


def parse_ios_hints(body: str) -> List[Dict]:
    """Hints come back as a plist (or JSON) in Apple's order (higher = more searched). Older responses
    carried a 'priority' (0-10000); as of Dec 2026 it is usually absent, so use 'position'."""
    def norm(h):
        if isinstance(h, dict):
            pr = h.get("priority")
            return {"term": h.get("term"), "priority": int(pr) if str(pr or "").isdigit() else pr}
        return {"term": str(h), "priority": None}

    def ranked(items):
        return [dict(x, position=i) for i, x in enumerate(items, 1)]
    if body.lstrip().startswith("{"):
        data = json.loads(body)
        return ranked([norm(h) for h in (data.get("hints") or data.get("results") or [])])
    import plistlib
    try:
        data = plistlib.loads(body.encode("utf-8"))
        return ranked([norm(h) for h in data.get("hints", [])])
    except Exception:
        terms = re.findall(r"<key>term</key>\s*<string>([^<]+)</string>", body)
        return ranked([{"term": html.unescape(t), "priority": None} for t in terms])


def parse_ios_page(page: str, app_id: str = "") -> Dict:
    """Parse apps.apple.com (2025+ Svelte layout): first <h1> = app name, the next element whose
    class contains 'subtitle' = subtitle. Falls back to JSON-LD / meta tags."""
    title = subtitle = None
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if h1:
        title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() or None
        tail = page[h1.end(): h1.end() + 4000]
        sm = re.search(r'class="[^"]*\bsubtitle\b[^"]*"[^>]*>\s*([^<]+?)\s*<', tail)
        if sm:
            subtitle = html.unescape(sm.group(1)).strip()
    ld = next((d for d in _jsonld(page) if d.get("@type") in ("SoftwareApplication", "MobileApplication")), {})
    agg = ld.get("aggregateRating") or {}
    og = _meta(page, "og:title") or ""
    return {"platform": "ios", "id": app_id,
            "title": title or ld.get("name") or og.replace(" App - App Store", "") or None,
            "subtitle": subtitle,
            "rating": agg.get("ratingValue"), "rating_count": agg.get("reviewCount") or agg.get("ratingCount"),
            "_note": "Best-effort HTML parse of the public product page; verify with WebFetch if null."}


def ios_page(app_id: str, country: str = "us") -> Dict:
    """Scrape the public apps.apple.com product page for fields the iTunes API omits (subtitle)."""
    return parse_ios_page(http_get(f"https://apps.apple.com/{country}/app/id{app_id}"), app_id)


# ---------------------------------------------------------------------------
# Google Play
# ---------------------------------------------------------------------------
def _jsonld(page: str) -> List[Dict]:
    out = []
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
        try:
            d = json.loads(m.group(1))
            out.extend(d if isinstance(d, list) else [d])
        except ValueError:
            continue
    return out


def _meta(page: str, name: str) -> Optional[str]:
    m = re.search(r'<meta[^>]+(?:name|property|itemprop)="%s"[^>]+content="([^"]*)"' % re.escape(name), page)
    return html.unescape(m.group(1)) if m else None


def parse_play_details(page: str, package: str) -> Dict:
    """Parse the public Play listing (verified against live pages, Dec 2026):
    JSON-LD `description` and og:description carry the SHORT description (<=80 chars);
    the full description is the `data-g-id="description"` block; screenshots have alt="Screenshot N of M"."""
    ld = next((d for d in _jsonld(page) if d.get("@type") in ("SoftwareApplication", "MobileApplication",
                                                                "VideoGame")), {})
    agg = ld.get("aggregateRating") or {}
    author = ld.get("author") or {}
    ld_desc = (ld.get("description") or "").strip()
    og_desc = (_meta(page, "og:description") or "").strip()
    short = next((x for x in (og_desc, ld_desc) if x and len(x) <= 80), None)
    desc = ""
    m = re.search(r'data-g-id="description"[^>]*>(.*?)</div>', page, re.S)
    if m:
        desc_html = re.sub(r"<br\s*/?>", "\n", m.group(1))
        desc = html.unescape(re.sub(r"<[^>]+>", "", desc_html)).strip()
    if not desc and ld_desc and ld_desc != short:
        desc = ld_desc
    title = ld.get("name") or (_meta(page, "og:title") or "").replace(" - Apps on Google Play", "")
    shots = re.findall(r'<img[^>]+src="(https://play-lh\.googleusercontent\.com/[^"]+)"[^>]+alt="Screenshot image"', page)
    shots += re.findall(r'<img[^>]+src="(https://play-lh\.googleusercontent\.com/[^"]+)"[^>]+alt="Screenshot \d+ of \d+"', page)
    installs = re.search(r'>([\d.,]+[KMB]?\+)</div><div[^>]*>Downloads<', page)
    updated = re.search(r'Updated on</div><div[^>]*>([^<]+)<', page)
    offers = ld.get("offers")
    return {
        "platform": "android",
        "id": package,
        "title": html.unescape(title or ""),
        "developer_name": author.get("name") if isinstance(author, dict) else None,
        "short_description": html.unescape(short) if short else None,
        "description": desc,
        "rating": float(agg["ratingValue"]) if agg.get("ratingValue") else None,
        "rating_count": int(agg["ratingCount"]) if agg.get("ratingCount") else None,
        "category": ld.get("applicationCategory"),
        "content_rating": ld.get("contentRating"),
        "price": offers[0].get("price") if isinstance(offers, list) and offers else None,
        "icon": ld.get("image"),
        "screenshots": [re.sub(r"=w\d+-h\d+.*$", "", u) for u in dict.fromkeys(shots)],
        "installs": installs.group(1) if installs else None,
        "updated": updated.group(1) if updated else None,
        "url": f"{PLAY}/store/apps/details?id={package}",
    }


def play_details(package: str, country: str = "us", lang: str = "en") -> Dict:
    url = f"{PLAY}/store/apps/details?{qs({'id': package, 'hl': lang, 'gl': country})}"
    return parse_play_details(http_get(url), package)


def parse_play_search(page: str) -> List[str]:
    ids = re.findall(r'/store/apps/details\?id=([A-Za-z0-9_.]+)', page)
    return list(dict.fromkeys(ids))


def play_search(term: str, country: str = "us", lang: str = "en") -> List[Dict]:
    url = f"{PLAY}/store/search?{qs({'q': term, 'c': 'apps', 'hl': lang, 'gl': country})}"
    return [{"rank": i, "id": pkg} for i, pkg in enumerate(parse_play_search(http_get(url)), 1)]


def play_suggest(term: str, country: str = "us", lang: str = "en") -> List[str]:
    """Google Play autocomplete via the PlayStoreUi batchexecute RPC (undocumented)."""
    inner = json.dumps([[None, [term], [10], [2], 4]])
    freq = json.dumps([[["IJ4APc", inner, None, "generic"]]])
    url = f"{PLAY}/_/PlayStoreUi/data/batchexecute?{qs({'rpcids': 'IJ4APc', 'hl': lang, 'gl': country})}"
    body = http_get(url, data=urllib.parse.urlencode({"f.req": freq}).encode(),
                    headers={"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
    for line in body.splitlines():
        if line.startswith('[["wrb.fr"'):
            outer = json.loads(line)
            payload = json.loads(outer[0][2]) if outer[0][2] else None
            if not payload:
                return []
            try:
                return [s[0] for s in payload[0][0]]
            except (TypeError, IndexError):
                return []
    return []


# ---------------------------------------------------------------------------
def rank(platform: str, app: str, terms: List[str], country: str = "us", lang: str = "en") -> List[Dict]:
    out = []
    for t in terms:
        try:
            if platform == "ios":
                res = ios_search(t, country, 200)
                pos = next((r["rank"] for r in res if str(r["id"]) == str(app) or r.get("bundle_id") == app), None)
                top = [r["title"] for r in res[:5]]
            else:
                res = play_search(t, country, lang)
                pos = next((r["rank"] for r in res if r["id"] == app), None)
                top = [r["id"] for r in res[:5]]
            out.append({"term": t, "rank": pos, "results_checked": len(res), "top5": top})
        except Exception as e:  # pragma: no cover - network
            out.append({"term": t, "rank": None, "error": str(e)})
        time.sleep(SLEEP)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("ios-lookup", "ios-page", "ios-search", "ios-reviews", "ios-suggest", "ios-top",
                 "play-details", "play-search", "play-suggest", "rank", "competitors"):
        sp = sub.add_parser(name)
        sp.add_argument("--country", default="us")
        sp.add_argument("--lang", default="en")
        sp.add_argument("--id")
        sp.add_argument("--bundle")
        sp.add_argument("--term")
        sp.add_argument("--terms")
        sp.add_argument("--app")
        sp.add_argument("--platform", choices=["ios", "android"])
        sp.add_argument("--limit", type=int, default=25)
        sp.add_argument("--pages", type=int, default=3)
        sp.add_argument("--chart", default="top-free")
        sp.add_argument("--genre")
        sp.add_argument("--out", help="also write JSON to this path")
        sp.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "ios-lookup":
        res = ios_lookup(a.id, a.bundle, a.country)
    elif a.cmd == "ios-page":
        res = ios_page(a.id, a.country)
    elif a.cmd == "ios-search":
        res = ios_search(a.term, a.country, a.limit)
    elif a.cmd == "ios-reviews":
        res = ios_reviews(a.id, a.country, a.pages)
    elif a.cmd == "ios-suggest":
        res = ios_suggest(a.term, a.country)
    elif a.cmd == "ios-top":
        res = ios_top(a.country, a.chart, a.genre, a.limit)
    elif a.cmd == "play-details":
        res = play_details(a.id, a.country, a.lang)
    elif a.cmd == "play-search":
        res = play_search(a.term, a.country, a.lang)
    elif a.cmd == "play-suggest":
        res = play_suggest(a.term, a.country, a.lang)
    elif a.cmd == "rank":
        res = rank(a.platform, a.app, [t.strip() for t in (a.terms or "").split(",") if t.strip()],
                   a.country, a.lang)
    elif a.cmd == "competitors":
        # top N apps for a term, with full metadata, for keywords.py extract
        if a.platform == "android":
            ids = [r["id"] for r in play_search(a.term, a.country, a.lang)[:a.limit]]
            res = []
            for pkg in ids:
                try:
                    res.append(play_details(pkg, a.country, a.lang))
                except Exception as e:  # pragma: no cover
                    print(f"skip {pkg}: {e}", file=sys.stderr)
                time.sleep(1.5)
        else:
            res = ios_search(a.term, a.country, a.limit)
    else:  # pragma: no cover
        ap.error("unknown command")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    emit(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
