"""Shared constants and helpers for claude-aso scripts.

Standard library only (Python 3.8+). Every script prints JSON to stdout when
called with --json so agents can parse results deterministically.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List, Optional

# ---------------------------------------------------------------------------
# Platform limits (verified against Apple / Google docs; see references/)
# ---------------------------------------------------------------------------
IOS_LIMITS = {
    "title": 30,              # App name
    "subtitle": 30,
    "keywords": 100,          # BYTES, comma separated
    "promotional_text": 170,  # not indexed, editable without a new version
    "description": 4000,      # not indexed for search on iOS
    "whats_new": 4000,
    "iap_display_name": 30,
    "iap_description": 45,
    "event_name": 30,
    "event_short_description": 50,
    "event_long_description": 120,
}

ANDROID_LIMITS = {
    "title": 30,
    "short_description": 80,
    "description": 4000,      # "full description"
    "whats_new": 500,         # release notes per language
    "promo_content_title": 80,
}

# Fields each store indexes for organic search ranking.
INDEXED_FIELDS = {
    "ios": ["title", "subtitle", "keywords", "developer_name", "iap_display_name", "event_name"],
    "android": ["title", "short_description", "description", "developer_name"],
}

# Words Apple ignores or that waste keyword-field bytes.
IOS_WASTED_WORDS = {
    "app", "apps", "the", "a", "an", "and", "or", "of", "for", "with", "to", "in",
    "on", "by", "my", "your", "iphone", "ipad", "ios", "apple", "free",
}

# Store-performance / pricing / promo terms prohibited in Play titles, icons and
# developer names, and disallowed as "irrelevant phrases" by App Review 2.3.7.
RANKING_PRICE_TERMS = [
    r"#\s?1\b", r"\bno\.?\s?1\b", r"\bnumber one\b", r"\bbest\b", r"\btop\b", r"\btop[- ]rated\b",
    r"(?<![-\w])free\b(?!-)", r"\bsale\b", r"\bdiscount(ed)?\b", r"\b\d+\s?% off\b", r"\bcheap(est)?\b",
    r"\$\s?\d", r"\bapp of the (year|day)\b", r"\beditor'?s choice\b", r"\bbest of play\b",
]
# Additional terms Google Play reviewers treat as store-performance / promo / CTA
# in the title, icon and developer name (industry-observed enforcement).
PLAY_EXTRA_TERMS = [
    r"\bnew\b", r"\bhot\b", r"\bpopular\b", r"\btrending\b", r"\bfirst\b", r"\bbonus\b",
    r"\bmillion(s)? (of )?(downloads|users|players)\b", r"\bdownload now\b", r"\binstall now\b",
    r"\bupdate now\b", r"\bno ads\b", r"\bad[- ]free\b", r"\bpromo(tion)?\b",
]
PERFORMANCE_TERMS = RANKING_PRICE_TERMS + PLAY_EXTRA_TERMS

OTHER_PLATFORM_TERMS_IOS = [r"\bandroid\b", r"\bgoogle play\b", r"\bplay store\b", r"\bgalaxy\b", r"\bpixel\b"]
OTHER_PLATFORM_TERMS_ANDROID = [r"\biphone\b", r"\bipad\b", r"\bios\b", r"\bapp store\b", r"\bapple watch\b"]

GENERIC_RELEASE_NOTES = [
    r"bug fixes and (performance )?improvements",
    r"minor (bug )?fixes",
    r"performance improvements",
    r"we update the app regularly",
    r"thanks for using",
]

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "for", "with", "to", "in", "on", "at", "by",
    "from", "is", "are", "be", "it", "its", "this", "that", "as", "your", "you", "our", "we",
    "my", "all", "can", "will", "more", "than", "into", "up", "out", "so", "do", "not", "no",
    "any", "each", "every", "via", "per", "&", "-",
}

USER_AGENT = "claude-aso/1.0 (+https://github.com/claude-aso)"

EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\u2B50\u2B06\u2194-\u21AA\u2705\u274C\u2728]"
)
REPEATED_SPECIAL_RE = re.compile(r"([!?*★☆♥❤~|•])\1+|[★☆]")


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------
def char_len(text: str) -> int:
    """Characters as the stores count them (Unicode code points, NFC)."""
    return len(unicodedata.normalize("NFC", text or ""))


def byte_len(text: str) -> int:
    return len((text or "").encode("utf-8"))


def tokenize(text: str) -> List[str]:
    text = (text or "").lower()
    text = text.replace("’", "'")
    return [t for t in re.findall(r"[\w][\w'+.-]*[\w+]|[\w]", text, flags=re.UNICODE)]


_IRREGULAR = {
    "children": "child", "people": "person", "men": "man", "women": "woman",
    "mice": "mouse", "geese": "goose", "feet": "foot", "teeth": "tooth",
}
_NO_STRIP = {"news", "glass", "class", "bus", "plus", "fitness", "business", "chess",
             "less", "boss", "dress", "kiss", "this", "yes", "gps", "ios", "analysis",
             "status", "focus", "bonus", "canvas", "atlas", "radius", "virus", "always",
             "series", "species", "lens", "sms", "dns", "maps", "ads", "pos", "stress",
             "wellness", "mindfulness", "happiness", "progress", "access", "express", "address"}


def singular(word: str) -> str:
    """Cheap English singularizer, good enough to detect plural duplicates."""
    w = word.lower()
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if len(w) <= 3 or w in _NO_STRIP or w.endswith("ss"):
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if re.search(r"(ches|shes|xes|zes|sses)$", w):
        return w[:-2]
    if w.endswith("s") and not w.endswith("us") and not w.endswith("is"):
        return w[:-1]
    return w


def find_patterns(text: str, patterns: Iterable[str]) -> List[str]:
    hits = []
    for p in patterns:
        m = re.search(p, text or "", flags=re.IGNORECASE)
        if m:
            hits.append(m.group(0))
    return hits


def all_caps_words(text: str, min_len: int = 4, allow: Iterable[str] = ()) -> List[str]:
    allow_set = {a.upper() for a in allow}
    out = []
    for w in re.findall(r"[A-Za-z]{%d,}" % min_len, text or ""):
        if w.isupper() and w not in allow_set:
            out.append(w)
    return out


# ---------------------------------------------------------------------------
# Listing loading (JSON file, fastlane directory, or store fetch output)
# ---------------------------------------------------------------------------
FIELD_ALIASES = {
    "name": "title", "app_name": "title", "trackName": "title",
    "short": "short_description", "shortDescription": "short_description",
    "full_description": "description", "fullDescription": "description",
    "release_notes": "whats_new", "releaseNotes": "whats_new", "recentChanges": "whats_new",
    "promotionalText": "promotional_text", "promo_text": "promotional_text",
    "sellerName": "developer_name", "artistName": "developer_name", "developer": "developer_name",
}

FASTLANE_IOS_FILES = {
    "name.txt": "title", "subtitle.txt": "subtitle", "keywords.txt": "keywords",
    "promotional_text.txt": "promotional_text", "description.txt": "description",
    "release_notes.txt": "whats_new",
}
FASTLANE_ANDROID_FILES = {
    "title.txt": "title", "short_description.txt": "short_description",
    "full_description.txt": "description", "video.txt": "video",
}
# Gradle Play Publisher (GPP): src/main/play/listings/<locale>/*.txt, release-notes/<locale>/default.txt
GPP_ANDROID_FILES = {
    "title.txt": "title", "short-description.txt": "short_description",
    "full-description.txt": "description", "video-url.txt": "video",
}


def normalize_listing(raw: Dict) -> Dict:
    out: Dict = {}
    for k, v in raw.items():
        out[FIELD_ALIASES.get(k, k)] = v
    plat = (out.get("platform") or "").lower()
    if plat in ("apple", "app store", "appstore", "iphone"):
        plat = "ios"
    if plat in ("google", "play", "google play", "googleplay"):
        plat = "android"
    out["platform"] = plat or ("android" if "short_description" in out else "ios")
    return out


def load_listing(path: str, platform: Optional[str] = None, locale: Optional[str] = None) -> List[Dict]:
    """Return a list of listings (one per locale).

    Accepts: a JSON file (object or list), a fastlane iOS metadata dir
    (fastlane/metadata), or a fastlane Android dir (fastlane/metadata/android).
    """
    p = Path(path)
    if p.is_file():
        data = json.loads(p.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("listings", [data])
        listings = [normalize_listing(i) for i in items]
        if platform:
            for l in listings:
                l["platform"] = platform
        return [l for l in listings if not locale or l.get("locale") == locale]
    if p.is_dir():
        if is_gpp_dir(p):
            return load_gpp(p, locale)
        return load_fastlane(p, platform, locale)
    raise FileNotFoundError(path)


def is_gpp_dir(p: Path) -> bool:
    """True for a Gradle Play Publisher 'play' dir (has listings/) or its listings/ dir."""
    return (p / "listings").is_dir() or (p.name == "listings" and any(
        (d / "full-description.txt").exists() or (d / "title.txt").exists() for d in p.iterdir() if d.is_dir()))


def load_gpp(root: Path, locale: Optional[str] = None) -> List[Dict]:
    play = root.parent if root.name == "listings" else root
    listings_dir = play / "listings"
    out: List[Dict] = []
    for loc_dir in sorted(d for d in listings_dir.iterdir() if d.is_dir()):
        if locale and loc_dir.name != locale:
            continue
        l = {"platform": "android", "locale": loc_dir.name, "_source": str(loc_dir), "_format": "gpp"}
        for fname, field in GPP_ANDROID_FILES.items():
            f = loc_dir / fname
            if f.exists():
                l[field] = f.read_text(encoding="utf-8").strip("\n")
        notes = play / "release-notes" / loc_dir.name / "default.txt"
        if notes.exists():
            l["whats_new"] = notes.read_text(encoding="utf-8").strip("\n")
        if any(k in l for k in ("title", "short_description", "description")):
            out.append(l)
    return out


def load_fastlane(root: Path, platform: Optional[str] = None, locale: Optional[str] = None) -> List[Dict]:
    listings: List[Dict] = []
    android_root = root / "android" if (root / "android").is_dir() else None
    if platform in (None, "android") and (android_root or root.name == "android"):
        base = android_root or root
        for loc_dir in sorted(d for d in base.iterdir() if d.is_dir()):
            if locale and loc_dir.name != locale:
                continue
            l = {"platform": "android", "locale": loc_dir.name, "_source": str(loc_dir)}
            for fname, field in FASTLANE_ANDROID_FILES.items():
                f = loc_dir / fname
                if f.exists():
                    l[field] = f.read_text(encoding="utf-8").strip("\n")
            changelogs = loc_dir / "changelogs"
            if changelogs.is_dir():
                notes = sorted(changelogs.glob("*.txt"), key=lambda x: (len(x.stem), x.stem))
                if notes:
                    l["whats_new"] = notes[-1].read_text(encoding="utf-8").strip("\n")
            if any(k in l for k in ("title", "short_description", "description")):
                listings.append(l)
    if platform in (None, "ios") and root.name != "android":
        for loc_dir in sorted(d for d in root.iterdir() if d.is_dir()):
            if loc_dir.name in ("android", "review_information", "trade_representative_contact_information"):
                continue
            if locale and loc_dir.name != locale:
                continue
            l = {"platform": "ios", "locale": loc_dir.name, "_source": str(loc_dir)}
            for fname, field in FASTLANE_IOS_FILES.items():
                f = loc_dir / fname
                if f.exists():
                    l[field] = f.read_text(encoding="utf-8").strip("\n")
            if any(k in l for k in ("title", "subtitle", "keywords", "description")):
                listings.append(l)
    return listings


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
def http_get(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 20,
             data: Optional[bytes] = None, retries: int = 2) -> str:
    hdrs = {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.8"}
    hdrs.update(headers or {})
    last: Optional[Exception] = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=hdrs, data=data)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset, errors="replace")
        except urllib.error.HTTPError as e:  # pragma: no cover - network
            last = e
            if e.code in (403, 404):
                break
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:  # pragma: no cover - network
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed: {last}")


def qs(params: Dict) -> str:
    return urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})


def emit(obj, as_json: bool = True, text: Optional[str] = None) -> None:
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # allow `| head` without tracebacks
    except (AttributeError, ValueError):
        pass
    if as_json or text is None:
        json.dump(obj, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(text.rstrip() + "\n")


def write_json(path: str, obj) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").lower() in ("1", "true", "yes")
