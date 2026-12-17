#!/usr/bin/env python3
"""Fetch public store data (no API keys needed).

iOS (Apple public endpoints)
  ios-lookup   --id 389801252 | --bundle com.example.app  [--country us]
  ios-page     --id 389801252 [--country us] [--lang es-MX]   -> product page: subtitle, ratings histogram,
                                                                 IAPs, privacy, events, screenshots, versions...
  ios-listing  --id 389801252 [--country us] [--lang es-MX]   -> listing JSON for metadata_lint (page + lookup)
  ios-locales  --id 389801252 [--country us]                  -> title/subtitle per storefront language
  ios-search   --term "habit tracker" [--country us] [--limit 25]   -> ranked results
  ios-reviews  --id 389801252 [--country us] [--pages 10]           -> recent reviews (RSS, max 10 pages)
  ios-suggest  --term "habit"  [--country us]                       -> App Store autocomplete hints
  ios-top      [--country us] [--chart top-free|top-paid|top-grossing] [--genre 6007] [--limit 100]

Android (public Google Play web pages)
  play-details --id com.example.app [--country us] [--lang en]
  play-listing --id com.example.app [--country us] [--lang en]      -> listing JSON for metadata_lint
  play-search  --term "habit tracker" [--country us] [--lang en]    -> ranked package ids
  play-suggest --term "habit" [--country us] [--lang en]            -> Play autocomplete

Rank / competitors
  rank --platform ios|android --app <id|package> --terms "a,b,c" [--country us]
  competitors --platform ios|android --term "habit tracker" [--limit 10]
  competitors --platform ios --terms "a,b,c" [--min-terms 2] [--exclude-id <own id>] [--with-subtitle]
      -> one merged list; each app carries _terms {term: rank} and _term_count

Every command prints JSON. With --out PATH the JSON goes to the file and stdout gets a one-line
summary ({"status":"ok","out":...,"count":N}). Network failures print {"status":"error","error":...}
and exit 2. Be polite: Apple's iTunes Search API is rate-limited (~20 calls/minute); the script sleeps
between batch calls and http_get backs off on 403/429. Endpoints are undocumented-but-public where
noted; if one changes, the script fails loudly and the agent should fall back to WebFetch of the page.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (APPLE_STOREFRONTS, IOS_STOREFRONT_LANGS, emit, http_get, qs,  # noqa: E402
                        web_to_asc_locale)

ITUNES = "https://itunes.apple.com"
APPS = "https://apps.apple.com"
PLAY = "https://play.google.com"
SLEEP = 3.1  # stay under ~20 req/min

LANGUAGES_NOTE = ("languages = languageCodesISO2A: the app's UI languages, not App Store localizations; "
                  "script variants are lost (zh-Hans and zh-Hant both become ZH). Use ios-locales for "
                  "store localizations.")
CURRENT_VERSION_NOTE = ("rating_current_version mirrors the all-time rating in the iTunes API as of Dec 2026; "
                        "don't use it to compare versions (use ios-reviews by version instead).")


# ---------------------------------------------------------------------------
# iOS
# ---------------------------------------------------------------------------
def normalize_itunes(r: Dict) -> Dict:
    langs = list(dict.fromkeys(r.get("languageCodesISO2A") or [])) or None
    return {
        "platform": "ios",
        "id": r.get("trackId"),
        "bundle_id": r.get("bundleId"),
        "title": r.get("trackName"),
        "developer_name": r.get("artistName") or r.get("sellerName"),
        "seller_name": r.get("sellerName"),
        "seller_url": r.get("sellerUrl"),
        "developer_id": r.get("artistId"),
        "developer_url": r.get("artistViewUrl"),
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
        "languages": langs,
        "icon": r.get("artworkUrl512") or r.get("artworkUrl100"),
        "screenshots": r.get("screenshotUrls") or [],
        "ipad_screenshots": r.get("ipadScreenshotUrls") or [],
        "url": r.get("trackViewUrl"),
        "supported_devices_count": len(r.get("supportedDevices") or []),
        "_note": "Subtitle, keyword field and promotional text are NOT exposed by the iTunes API; "
                 "use `store_fetch.py ios-page` (subtitle, promo, IAPs, privacy...) or `ios-listing`. "
                 + LANGUAGES_NOTE + " " + CURRENT_VERSION_NOTE,
    }


def _lookup_raw(app_id: Optional[str] = None, bundle: Optional[str] = None, country: str = "us") -> Dict:
    params = {"country": country, "entity": "software"}
    if app_id:
        params["id"] = app_id
    elif bundle:
        params["bundleId"] = bundle
    else:
        raise RuntimeError("--id or --bundle required")
    data = json.loads(http_get(f"{ITUNES}/lookup?{qs(params)}"))
    if not data.get("results"):
        raise RuntimeError(f"No app found for {app_id or bundle} in {country}")
    return data["results"][0]


def ios_lookup(app_id: Optional[str] = None, bundle: Optional[str] = None, country: str = "us") -> Dict:
    return normalize_itunes(_lookup_raw(app_id, bundle, country))


def ios_search(term: str, country: str = "us", limit: int = 25) -> List[Dict]:
    params = {"term": term, "country": country, "entity": "software", "limit": min(limit, 200)}
    data = json.loads(http_get(f"{ITUNES}/search?{qs(params)}"))
    out = []
    for i, r in enumerate(data.get("results", []), 1):
        n = normalize_itunes(r)
        n["rank"] = i
        out.append(n)
    return out


def ios_reviews(app_id: str, country: str = "us", pages: int = 10) -> List[Dict]:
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


def storefront_id(country: str) -> Optional[str]:
    return APPLE_STOREFRONTS.get((country or "").lower())


def ios_suggest(term: str, country: str = "us") -> List[Dict]:
    """App Store search hints (undocumented). Returns plist or JSON depending on version.

    The X-Apple-Store-Front header is "<storefront id>,<client id>": 29 is the iPhone App Store
    client (not a language). The storefront's default language is used."""
    url = (f"https://search.itunes.apple.com/WebObjects/MZSearchHints.woa/wa/hints?"
           f"{qs({'clientApplication': 'Software', 'term': term})}")
    sf = storefront_id(country)
    if not sf:
        print(f"warning: unknown App Store country '{country}'; no storefront id known, "
              f"falling back to US (143441) hints", file=sys.stderr)
        sf = "143441"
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


# ---- apps.apple.com product page --------------------------------------------------------------
_TOP_CHARTS = {"top-free": "topfreeapplications", "top-paid": "toppaidapplications",
               "top-grossing": "topgrossingapplications"}


def ios_top(country: str = "us", chart: str = "top-free", genre: Optional[str] = None,
            limit: int = 100) -> List[Dict]:
    """Top chart via the legacy iTunes RSS feed (max 200)."""
    feed = _TOP_CHARTS.get(chart, chart)
    url = f"{ITUNES}/{country}/rss/{feed}/limit={max(1, min(limit, 200))}"
    if genre:
        url += f"/genre={genre}"
    data = json.loads(http_get(url + "/json")).get("feed", {})
    entries = data.get("entry") or []
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for i, e in enumerate(entries, 1):
        attrs = (e.get("id") or {}).get("attributes") or {}
        cat = ((e.get("category") or {}).get("attributes") or {})
        out.append({"rank": i, "id": attrs.get("im:id"), "bundle_id": attrs.get("im:bundleId"),
                    "title": (e.get("im:name") or {}).get("label"),
                    "developer_name": (e.get("im:artist") or {}).get("label"),
                    "category": cat.get("label"), "genre_id": cat.get("im:id")})
    return out


def _serialized_data(page: str) -> Optional[Dict]:
    """The 2025+ Svelte page embeds its full view model as JSON in #serialized-server-data."""
    m = re.search(r'<script[^>]*id="serialized-server-data"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
        first = (d.get("data") or [None])[0] or {}
        return {"intent": first.get("intent") or {}, "data": first.get("data") or {}}
    except (ValueError, AttributeError, IndexError):
        return None


def _rgb_hex(c: Optional[Dict]) -> Optional[str]:
    if not isinstance(c, dict):
        return None
    try:
        return "#" + "".join("%02x" % int(round(float(c.get(k, 0) or 0) * 255)) for k in ("red", "green", "blue"))
    except (TypeError, ValueError):
        return None


def _apple_date(s: Optional[str]) -> Optional[str]:
    """'Tue Dec 15 2026 02:19:34 GMT+0000 (...)' -> '2026-12-15T02:19:34Z' (ISO strings pass through)."""
    if not s:
        return None
    m = re.match(r"\w{3} (\w{3}) (\d{1,2}) (\d{4}) (\d\d:\d\d:\d\d)", s)
    if m:
        try:
            dt = datetime.strptime(" ".join(m.groups()), "%b %d %Y %H:%M:%S")
            return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            pass
    return s


def _items(shelf) -> List[Dict]:
    return [i for i in ((shelf or {}).get("items") or []) if isinstance(i, dict)]


def _raw_text(linkable) -> str:
    st = ((linkable or {}).get("styledText") or {})
    return st.get("rawText") or ""


def _link_urls(*shelf_items) -> Dict[str, Optional[str]]:
    kinds = {"safari": "website", "questionmark.circle": "support", "hand.raised.fill": "privacy",
             "doc.plaintext": "eula"}
    out: Dict[str, Optional[str]] = {"website": None, "support": None, "privacy": None, "eula": None}
    for items in shelf_items:
        for link in items or []:
            kind = kinds.get(link.get("systemImageName") or "")
            act = link.get("clickAction") or {}
            url = act.get("url") or act.get("pageUrl")
            if kind and url and not out.get(kind):
                out[kind] = url
    return out


def _parse_serialized(sd: Dict) -> Dict:
    d = sd["data"]
    sm = d.get("shelfMapping") or {}
    lockup = d.get("lockup") or {}
    res: Dict = {"language": sd["intent"].get("language"), "storefront": sd["intent"].get("storefront"),
                 "title": d.get("title") or lockup.get("title"), "subtitle": lockup.get("subtitle") or None,
                 "bundle_id": lockup.get("bundleId"), "is_editors_choice": bool(lockup.get("isEditorsChoice"))}

    # ratings + histogram (5★ first)
    pr = next(iter(_items(sm.get("productRatings"))), {})
    hist = pr.get("ratingCounts") or []
    res["rating"] = pr.get("ratingAverage")
    res["rating_count"] = int(round(pr["totalNumberOfRatings"])) if pr.get("totalNumberOfRatings") is not None else None
    res["rating_histogram"] = ({str(5 - i): int(round(v)) for i, v in enumerate(hist[:5])} if hist else None)

    # information ribbon: rating, age rating, chart position / category
    res.update({"age_rating": None, "chart_rank": None, "category": None})
    for b in _items(sm.get("informationRibbon")):
        key, content = b.get("key"), b.get("content") or {}
        if key == "rating" and res["rating"] is None:
            res["rating"], res["rating_count"] = content.get("rating"), content.get("ratingCount")
        elif key == "contentRating":
            res["age_rating"] = content.get("contentRating")
        elif key == "chartPosition":
            dest = (b.get("clickAction") or {}).get("destination") or {}
            pos = str(content.get("position") or "")
            res["chart_rank"] = {"position": int(pos) if pos.isdigit() else pos or None,
                                 "category": b.get("caption"), "genre_id": dest.get("genreId"),
                                 "chart": dest.get("chart")}
            res["category"] = b.get("caption")
        elif key == "category":
            res["category"] = b.get("caption")
        elif key == "editorsChoice":
            res["is_editors_choice"] = True

    # description (the page prepends the promotional text to it; see split_promotional_text)
    desc_item = next(iter(_items(sm.get("description"))), {})
    res["description_page"] = ((desc_item.get("paragraph") or {}).get("text"))
    dev = desc_item.get("developerAction") or {}
    res["developer_name"] = dev.get("title")
    res["developer_url"] = dev.get("pageUrl")
    res["developer_links"] = _link_urls(desc_item.get("developerLinks"), _items(sm.get("notPurchasedLinks")))

    # versions
    mrv = sm.get("mostRecentVersion") or {}
    latest = next(iter(_items(mrv)), {})
    history = []
    for page in ((((mrv.get("seeAllAction") or {}).get("pageData") or {}).get("shelves")) or []):
        for it in _items(page):
            history.append({"version": (it.get("primarySubtitle") or "").replace("Version ", "") or None,
                            "date": _apple_date(it.get("secondarySubtitle")), "notes": it.get("text")})
    if not history and latest:
        history.append({"version": re.sub(r"^\D+", "", latest.get("primarySubtitle") or "") or None,
                        "date": _apple_date(latest.get("secondarySubtitle")), "notes": latest.get("text")})
    res["whats_new"] = latest.get("text")
    res["version"] = history[0]["version"] if history else None
    res["version_history"] = history

    # information annotations (titles are localized; structured fields are detected by shape)
    info: Dict[str, Optional[str]] = {}
    iaps, compat = [], []
    for a in _items(sm.get("information")):
        info[a.get("title") or ""] = a.get("summary")
        for it in a.get("items") or []:
            if it.get("$kind") == "textPair":
                iaps.append({"name": it.get("leadingText"), "price": it.get("trailingText")})
            elif it.get("$kind") == "linkableText":
                lt = it.get("linkableText") or {}
                if (lt.get("styledText") or {}).get("rawTextType") == "text/markdown":
                    m = re.match(r"\*\*(.+?)\*\*\s*\n?(.*)", _raw_text(lt), re.S)
                    if m:
                        compat.append({"device": m.group(1).strip(), "requirement": m.group(2).strip()})
    res["information"] = info
    res["compatibility"] = compat
    promoted = []
    for it in _items(sm.get("subscriptions")):
        titles = ((it.get("offerDisplayProperties") or {}).get("titles") or {})
        promoted.append({"name": it.get("title"), "product_id": it.get("productIdentifier"),
                         "price": titles.get("standard"), "description": it.get("description"),
                         "is_subscription": it.get("isSubscription")})
    res["in_app_purchases"] = iaps or [{"name": p["name"], "price": p["price"]} for p in promoted]
    res["promoted_in_app_purchases"] = promoted
    res["has_in_app_purchases"] = bool((d.get("titleOfferDisplayProperties") or {}).get("hasInAppPurchases")
                                       or iaps or promoted)

    # privacy nutrition label
    res["privacy_data_types"] = [
        {"type": t.get("identifier"), "title": t.get("title"),
         "categories": [c.get("title") for c in (t.get("categories") or []) if isinstance(c, dict)]}
        for t in _items(sm.get("privacyTypes"))]

    # accessibility nutrition label
    feats = []
    for it in _items(sm.get("accessibilityFeatures")):
        feats += [f.get("title") for f in (it.get("features") or []) if isinstance(f, dict)]
    res["accessibility_declared"] = bool(sm.get("accessibilityFeatures"))
    res["accessibility_features"] = feats

    # in-app events
    res["app_events"] = [
        {"title": e.get("title"), "badge": e.get("kind"), "status": e.get("appEventBadgeKind"),
         "short": e.get("subtitle"), "long": e.get("detail"), "start": e.get("startDate"),
         "end": e.get("endDate"), "id": e.get("appEventId")}
        for e in _items(sm.get("appEvents")) if e.get("promotionType", "appEvent") == "appEvent"]

    # screenshots / app previews per device class
    shots: Dict[str, Dict] = {}
    videos = 0
    for key, shelf in sm.items():
        if not key.startswith("product_media_") or not shelf:
            continue
        plat = (((shelf.get("contentsMetadata") or {}).get("platform")) or {})
        mtype = plat.get("mediaType") or key[len("product_media_"):].strip("_")
        entry = shots.setdefault(mtype, {"app_platform": plat.get("appPlatform"), "screenshots": [],
                                         "videos": 0})
        for it in _items(shelf):
            art = it.get("screenshot")
            if it.get("video"):
                entry["videos"] += 1
                videos += 1
                art = art or (it["video"].get("preview"))
                if not it.get("screenshot"):
                    continue
            if art:
                entry["screenshots"].append({"url_template": art.get("template"), "width": art.get("width"),
                                             "height": art.get("height"),
                                             "bg_color": _rgb_hex(art.get("backgroundColor"))})
        entry["count"] = len(entry["screenshots"])
    res["screenshots"] = shots
    res["has_video"] = videos > 0
    res["video_count"] = videos
    icon = lockup.get("icon") or {}
    res["icon_template"] = icon.get("template")
    res["capabilities"] = [c.get("type") for c in _items(sm.get("capabilities"))]
    return res


def split_promotional_text(page_description: Optional[str], lookup_description: Optional[str]):
    """The product page shows promotional text + description as one paragraph. Given the iTunes
    description, return (promotional_text, description). promotional_text is '' when the page
    proves there is none, None when it can't be derived (texts disagree)."""
    if not page_description or not lookup_description:
        return None, page_description or lookup_description
    pd, ld = page_description.replace("\r\n", "\n").strip(), lookup_description.replace("\r\n", "\n").strip()
    if pd == ld:
        return "", ld
    if pd.endswith(ld):
        return pd[: -len(ld)].strip(), ld
    return None, pd


def parse_ios_page(page: str, app_id: str = "", lookup_description: Optional[str] = None) -> Dict:
    """Parse apps.apple.com. Prefers the embedded serialized JSON of the 2025+ Svelte page; falls back to
    the first <h1> + '.subtitle' element and JSON-LD for older/stripped pages."""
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
    out: Dict = {"platform": "ios", "id": app_id,
                 "title": title or ld.get("name") or og.replace(" App - App Store", "") or None,
                 "subtitle": subtitle,
                 "rating": agg.get("ratingValue"),
                 "rating_count": agg.get("reviewCount") or agg.get("ratingCount")}
    sd = _serialized_data(page)
    if sd:
        parsed = _parse_serialized(sd)
        for k, v in parsed.items():
            if v is not None or k not in out:
                out[k] = v
        out["_parsed_from"] = "serialized-server-data"
    else:
        out["_parsed_from"] = "html"
    if ld.get("keywords"):
        out["store_tags"] = ld.get("keywords")
    # Pages without a subtitle in the requested language show the category name instead.
    cat = out.get("category")
    out["subtitle_is_category"] = bool(out.get("subtitle") and cat and
                                       out["subtitle"].strip().casefold() == cat.strip().casefold())
    if out["subtitle_is_category"]:
        out["subtitle"] = None
    if "description_page" in out:
        promo, desc = split_promotional_text(out.pop("description_page"), lookup_description)
        out["promotional_text"] = promo
        out["description"] = desc
    out["_note"] = ("Parsed from the public product page. promotional_text is prepended to the description on "
                    "the page; it is only split out when the iTunes description is known (ios-listing does "
                    "this): '' = none, null = unknown. subtitle_is_category=true means the locale has no "
                    "subtitle and Apple shows the category name.")
    return out


def ios_page_url(app_id: str, country: str = "us", lang: Optional[str] = None) -> str:
    url = f"{APPS}/{country}/app/id{app_id}"
    return url + (f"?{qs({'l': lang})}" if lang else "")


def ios_page(app_id: str, country: str = "us", lang: Optional[str] = None,
             lookup_description: Optional[str] = None) -> Dict:
    """Scrape the public apps.apple.com product page for fields the iTunes API omits."""
    res = parse_ios_page(http_get(ios_page_url(app_id, country, lang)), app_id, lookup_description)
    res["requested_language"] = lang
    return res


def build_ios_listing(page: Dict, lookup: Optional[Dict], locale: Optional[str] = None) -> Dict:
    """Raw listing JSON (metadata_lint input) from ios-page + ios-lookup output."""
    lookup = lookup or {}
    lang = locale or web_to_asc_locale(page.get("language")) or "en-US"
    promo = page.get("promotional_text")
    unavailable = ["keywords"]
    listing = {"platform": "ios", "locale": lang, "title": page.get("title") or lookup.get("title"),
               "subtitle": page.get("subtitle"),
               "description": page.get("description") or lookup.get("description"),
               "promotional_text": promo,
               "whats_new": page.get("whats_new") or lookup.get("whats_new"),
               "developer_name": lookup.get("developer_name") or page.get("developer_name"),
               "in_app_purchases": [p.get("name") for p in page.get("promoted_in_app_purchases") or []
                                    if p.get("name")]}
    if promo is None:
        unavailable.append("promotional_text")
        listing.pop("promotional_text")
    if page.get("subtitle_is_category"):
        listing["subtitle_is_category"] = True
    # identity + categories: keywords.py coverage (--ranks default app id) and pack (category words) read these
    for key, val in (("id", page.get("id") or lookup.get("id")), ("bundle_id", lookup.get("bundle_id")),
                     ("primary_genre", lookup.get("primary_genre") or page.get("category")),
                     ("genres", lookup.get("genres") or ([page["category"]] if page.get("category") else None))):
        if val:
            listing[key] = val
    listing["_source"] = "store"
    listing["_unavailable"] = unavailable
    listing["_note"] = ("Built from public store data. The keyword field is never public: verify it in App Store "
                        "Connect. subtitle=null + subtitle_is_category means no subtitle in this locale.")
    return listing


def ios_listing(app_id: str, country: str = "us", lang: Optional[str] = None) -> Dict:
    lookup = ios_lookup(app_id, None, country)
    time.sleep(1)
    page = ios_page(app_id, country, lang, lookup.get("description"))
    return build_ios_listing(page, lookup)


def locale_report(default_page: Dict, page: Dict, requested: str, is_default: bool) -> Dict:
    served = page.get("language")
    lang_mismatch = bool(served and requested and
                         served.lower().split("-")[0] != requested.lower().split("-")[0])
    same_desc = (page.get("description") or "") == (default_page.get("description") or "")
    fallback = (not is_default) and (lang_mismatch or (same_desc and (
        page.get("subtitle_is_category") or (page.get("subtitle") or None) == default_page.get("subtitle"))))
    return {"locale": requested, "asc_locale": web_to_asc_locale(requested), "served_language": served,
            "is_default": is_default, "title": page.get("title"), "subtitle": page.get("subtitle"),
            "subtitle_is_category": page.get("subtitle_is_category", False),
            "description_same_as_default": same_desc if not is_default else None,
            "is_fallback": bool(fallback)}


def ios_locales(app_id: str, country: str = "us") -> Dict:
    langs = IOS_STOREFRONT_LANGS.get(country.lower())
    if not langs:
        print(f"warning: no language table for storefront '{country}' (see references/localization.md); "
              f"checking the default page only", file=sys.stderr)
        langs = []
    default = ios_page(app_id, country)
    rows = [locale_report(default, default, default.get("language") or (langs[0] if langs else ""), True)]
    for lang in langs:
        if default.get("language") and lang.lower() == default["language"].lower():
            continue
        time.sleep(SLEEP)
        try:
            rows.append(locale_report(default, ios_page(app_id, country, lang), lang, False))
        except RuntimeError as e:
            rows.append({"locale": lang, "status": "error", "error": str(e)})
    return {"id": app_id, "country": country, "locales": rows,
            "localized": [r["locale"] for r in rows if not r.get("is_fallback") and r.get("status") != "error"],
            "_note": "is_fallback = Apple served the default listing (same description and the subtitle is "
                     "the category name or unchanged): this language has no localization of its own."}


# ---------------------------------------------------------------------------
# Google Play
# ---------------------------------------------------------------------------
def _jsonld(page: str) -> List[Dict]:
    out = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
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


def build_play_listing(details: Dict, locale: str = "en-US") -> Dict:
    return {"platform": "android", "locale": locale, "title": details.get("title"),
            "short_description": details.get("short_description"), "description": details.get("description"),
            "developer_name": details.get("developer_name"),
            "_source": "store", "_unavailable": ["whats_new"],
            "_note": "Built from the public Play page; release notes are not parsed."}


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
# Rank / competitors
# ---------------------------------------------------------------------------
def rank_row(term: str, pos: Optional[int] = None, checked: int = 0, top5: Optional[List] = None,
             error: Optional[str] = None) -> Dict:
    """Uniform rank row. rank=null + not_ranked_in_top=N means 'checked N results, app absent';
    status='error' means the request failed (rank unknown)."""
    if error is not None:
        return {"term": term, "rank": None, "not_ranked_in_top": None, "results_checked": 0, "top5": [],
                "status": "error", "error": error}
    return {"term": term, "rank": pos, "not_ranked_in_top": checked if pos is None else None,
            "results_checked": checked, "top5": top5 or [], "status": "ok"}


def rank(platform: str, app: str, terms: List[str], country: str = "us", lang: str = "en") -> List[Dict]:
    out = []
    for i, t in enumerate(terms):
        if i:
            time.sleep(SLEEP)
        try:
            if platform == "ios":
                res = ios_search(t, country, 200)
                pos = next((r["rank"] for r in res if str(r["id"]) == str(app) or r.get("bundle_id") == app), None)
                top = [r["title"] for r in res[:5]]
            else:
                res = play_search(t, country, lang)
                pos = next((r["rank"] for r in res if r["id"] == app), None)
                top = [r["id"] for r in res[:5]]
            out.append(rank_row(t, pos, len(res), top))
        except Exception as e:  # pragma: no cover - network
            out.append(rank_row(t, error=str(e)))
    return out


def competitors(platform: str, term: str, country: str = "us", lang: str = "en", limit: int = 10) -> List[Dict]:
    """Top `limit` apps for a term with full metadata. iTunes sometimes returns fewer results than
    asked for, so request limit+5 and truncate."""
    if platform == "android":
        ids = [r["id"] for r in play_search(term, country, lang)[:limit]]
        res = []
        for i, pkg in enumerate(ids):
            if i:
                time.sleep(1.5)
            try:
                d = play_details(pkg, country, lang)
                d["rank"] = i + 1
                res.append(d)
            except Exception as e:  # pragma: no cover
                print(f"skip {pkg}: {e}", file=sys.stderr)
        return res
    res = ios_search(term, country, limit + 5)[:limit]
    if len(res) < limit:
        print(f"note: iTunes returned {len(res)} results for '{term}' (asked {limit})", file=sys.stderr)
    return res


def merge_competitors(per_term: Dict[str, List[Dict]], min_terms: int = 1,
                      exclude_ids: Optional[List[str]] = None) -> List[Dict]:
    """Merge per-term result lists into one list; each app gets _terms {term: rank} and _term_count.
    Sorted by number of terms (desc), then mean rank (asc)."""
    excl = {str(x) for x in (exclude_ids or []) if x}
    merged: Dict[str, Dict] = {}
    for term, rows in per_term.items():
        for pos, r in enumerate(rows, 1):
            key = str(r.get("id"))
            if key in excl or str(r.get("bundle_id")) in excl:
                continue
            app = merged.setdefault(key, {k: v for k, v in r.items() if k != "rank"})
            app.setdefault("_terms", {})[term] = r.get("rank") or pos
    out = []
    for app in merged.values():
        app["_term_count"] = len(app["_terms"])
        app["_mean_rank"] = round(sum(app["_terms"].values()) / len(app["_terms"]), 2)
        if app["_term_count"] >= min_terms:
            out.append(app)
    out.sort(key=lambda a: (-a["_term_count"], a["_mean_rank"]))
    return out


def competitors_multi(platform: str, terms: List[str], country: str = "us", lang: str = "en",
                      limit: int = 10, min_terms: int = 1, exclude_ids: Optional[List[str]] = None,
                      with_subtitle: bool = False) -> List[Dict]:
    per_term: Dict[str, List[Dict]] = {}
    for i, t in enumerate(terms):
        if i:
            time.sleep(SLEEP)
        try:
            if platform == "android":
                per_term[t] = play_search(t, country, lang)[:limit]
            else:
                per_term[t] = ios_search(t, country, limit + 5)[:limit]
        except RuntimeError as e:
            print(f"skip term '{t}': {e}", file=sys.stderr)
    merged = merge_competitors(per_term, min_terms, exclude_ids)
    if platform == "android":
        detailed = []
        for i, app in enumerate(merged):
            if i:
                time.sleep(1.5)
            try:
                d = play_details(app["id"], country, lang)
                d.update({k: v for k, v in app.items() if k.startswith("_")})
                detailed.append(d)
            except Exception as e:  # pragma: no cover
                print(f"skip {app['id']}: {e}", file=sys.stderr)
        return detailed
    if with_subtitle:
        for app in merged:
            time.sleep(SLEEP)
            try:
                page = ios_page(str(app["id"]), country)
                app["subtitle"] = page.get("subtitle")
                app["subtitle_is_category"] = page.get("subtitle_is_category")
            except RuntimeError as e:
                app["subtitle"] = None
                print(f"subtitle failed for {app['id']}: {e}", file=sys.stderr)
    return merged


# ---------------------------------------------------------------------------
def _summary(cmd: str, res, out: str) -> Dict:
    s: Dict = {"status": "ok", "cmd": cmd, "out": out}
    if isinstance(res, list):
        s["count"] = len(res)
        errs = sum(1 for r in res if isinstance(r, dict) and r.get("status") == "error")
        if errs:
            s["errors"] = errs
        if cmd == "rank":
            s["ranked"] = sum(1 for r in res if r.get("rank"))
    elif isinstance(res, dict):
        s["count"] = len(res.get("locales") or []) if "locales" in res else 1
    return s


def _terms(a) -> List[str]:
    return [t.strip() for t in (a.terms or "").split(",") if t.strip()]


def run(a) -> object:
    lang = a.lang or "en"
    if a.cmd == "ios-lookup":
        return ios_lookup(a.id, a.bundle, a.country)
    if a.cmd == "ios-page":
        return ios_page(a.id, a.country, a.lang)
    if a.cmd == "ios-listing":
        return ios_listing(a.id, a.country, a.lang)
    if a.cmd == "ios-locales":
        return ios_locales(a.id, a.country)
    if a.cmd == "ios-search":
        return ios_search(a.term, a.country, a.limit)
    if a.cmd == "ios-reviews":
        return ios_reviews(a.id, a.country, a.pages)
    if a.cmd == "ios-suggest":
        return ios_suggest(a.term, a.country)
    if a.cmd == "ios-top":
        return ios_top(a.country, a.chart, a.genre, a.limit)
    if a.cmd == "play-details":
        return play_details(a.id, a.country, lang)
    if a.cmd == "play-listing":
        loc = lang if "-" in lang else f"{lang}-{a.country.upper()}"
        return build_play_listing(play_details(a.id, a.country, lang), loc)
    if a.cmd == "play-search":
        return play_search(a.term, a.country, lang)
    if a.cmd == "play-suggest":
        return play_suggest(a.term, a.country, lang)
    if a.cmd == "rank":
        return rank(a.platform, a.app, _terms(a), a.country, lang)
    if a.cmd == "competitors":
        excl = [x.strip() for x in (a.exclude_id or "").split(",") if x.strip()]
        if a.terms:
            return competitors_multi(a.platform or "ios", _terms(a), a.country, lang, a.limit, a.min_terms,
                                     excl, a.with_subtitle)
        res = competitors(a.platform or "ios", a.term, a.country, lang, a.limit)
        return [r for r in res if str(r.get("id")) not in excl and str(r.get("bundle_id")) not in excl]
    raise RuntimeError(f"unknown command {a.cmd}")  # pragma: no cover


COMMANDS = ("ios-lookup", "ios-page", "ios-listing", "ios-locales", "ios-search", "ios-reviews", "ios-suggest",
            "ios-top", "play-details", "play-listing", "play-search", "play-suggest", "rank", "competitors")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in COMMANDS:
        sp = sub.add_parser(name)
        sp.add_argument("--country", default="us")
        sp.add_argument("--lang", default=None,
                        help="Play: hl language (default en). iOS page: ?l= page language, e.g. es-MX")
        sp.add_argument("--id")
        sp.add_argument("--bundle")
        sp.add_argument("--term")
        sp.add_argument("--terms")
        sp.add_argument("--app")
        sp.add_argument("--platform", choices=["ios", "android"])
        sp.add_argument("--limit", type=int, default=25)
        sp.add_argument("--pages", type=int, default=10)
        sp.add_argument("--chart", default="top-free")
        sp.add_argument("--genre")
        sp.add_argument("--min-terms", type=int, default=1, help="competitors --terms: keep apps in >= N terms")
        sp.add_argument("--exclude-id", help="competitors: drop these app ids/bundles (comma separated)")
        sp.add_argument("--with-subtitle", action="store_true",
                        help="competitors --terms (iOS): fetch each app's subtitle from its product page")
        sp.add_argument("--out", help="write JSON to this path; stdout gets a one-line summary")
        sp.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd in ("ios-lookup", "ios-page", "ios-listing", "ios-locales", "ios-reviews", "play-details",
                 "play-listing") and not (a.id or (a.cmd == "ios-lookup" and a.bundle)):
        ap.error(f"{a.cmd} needs --id")
    if a.cmd in ("ios-search", "ios-suggest", "play-search", "play-suggest") and not a.term:
        ap.error(f"{a.cmd} needs --term")
    if a.cmd == "competitors" and not (a.term or a.terms):
        ap.error("competitors needs --term or --terms")
    if a.cmd == "rank" and not (a.platform and a.app and a.terms):
        ap.error("rank needs --platform, --app and --terms")
    try:
        res = run(a)
    except (RuntimeError, ValueError, OSError) as e:
        emit({"status": "error", "error": str(e), "cmd": a.cmd})
        return 2
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        sys.stdout.write(json.dumps(_summary(a.cmd, res, a.out), ensure_ascii=False) + "\n")
        return 0
    emit(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
