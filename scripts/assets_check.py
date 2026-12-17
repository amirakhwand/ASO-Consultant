#!/usr/bin/env python3
"""Validate store graphic assets (icon, screenshots, feature graphic) by size,
format, count and aspect ratio. Pure standard library: reads PNG/JPEG headers.

  assets_check.py --platform ios     --dir fastlane/screenshots/en-US [--icon AppIcon1024.png]
  assets_check.py --platform android --dir fastlane/metadata/android/en-US/images
  assets_check.py --platform ios --manifest media.json   # store-only audit, no local files

--manifest takes the sizes of the live listing instead of files on disk:
either a JSON list [{"device": "iphone_6_5", "width": 1242, "height": 2688}, ...]
or the JSON written by `store_fetch.py ios-page` (its "screenshots" block is
read). Android device names: phone, tablet7 / sevenInch, tablet10 / tenInch,
tv, wear, foldable.

Exact pixel sizes come from Apple's "Screenshot specifications" and Google's
"Add preview assets" pages; see references/ios-app-store.md section 3,
references/google-play.md section 3 and references/conversion-creatives.md
(what the frames should say). The script reads PNG/JPEG headers only, so the
icon alpha check uses the PNG color type.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import emit  # noqa: E402

# Accepted iOS screenshot sizes (portrait; landscape = swapped).
IOS_SCREENSHOT_SIZES = {
    "iphone_duo_outer": [(1398, 2034)],
    "iphone_duo_inner": [(2007, 2853)],
    "iphone_6.9": [(1320, 2868), (1290, 2796), (1260, 2736)],
    "iphone_6.5": [(1284, 2778), (1242, 2688)],
    "iphone_6.3": [(1206, 2622), (1179, 2556)],
    "iphone_6.1": [(1170, 2532), (1125, 2436), (1080, 2340)],
    "iphone_5.5": [(1242, 2208)],
    "iphone_4.7": [(750, 1334)],
    "iphone_4": [(640, 1096), (640, 1136)],
    "ipad_13": [(2064, 2752), (2048, 2732)],
    "ipad_12.9": [(2048, 2732)],
    "ipad_11": [(1488, 2266), (1668, 2420), (1668, 2388), (1640, 2360), (1512, 2316)],
    "ipad_10.5": [(1668, 2224)],
    "ipad_9.7": [(1536, 2048)],
    "mac": [(1280, 800), (1440, 900), (2560, 1600), (2880, 1800)],
    "apple_tv": [(1920, 1080), (3840, 2160)],
    "watch": [(422, 514), (410, 502), (416, 496), (396, 484), (368, 448), (312, 390)],
    "vision_pro": [(3840, 2160)],
}
IOS_MAX_SCREENSHOTS = 10


def image_size(path: Path) -> Optional[Tuple[int, int, str, bool]]:
    """Return (width, height, format, has_alpha) for PNG/JPEG, else None."""
    with path.open("rb") as fh:
        head = fh.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            color_type = head[25]
            return w, h, "png", color_type in (4, 6)
        if head[:2] == b"\xff\xd8":
            fh.seek(2)
            while True:
                marker = fh.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    return None
                if marker[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    fh.read(3)
                    h, w = struct.unpack(">HH", fh.read(4))
                    return w, h, "jpeg", False
                seg_len = struct.unpack(">H", fh.read(2))[0]
                fh.seek(seg_len - 2, 1)
    return None


def classify_ios(w: int, h: int) -> Optional[str]:
    for name, sizes in IOS_SCREENSHOT_SIZES.items():
        for sw, sh in sizes:
            if (w, h) in ((sw, sh), (sh, sw)):
                return name
    return None


def ios_family(cls: str) -> str:
    """iphone | ipad | watch | mac | apple_tv | vision_pro"""
    for fam in ("iphone", "ipad", "watch", "mac", "apple_tv", "vision_pro"):
        if cls.startswith(fam):
            return fam
    return cls


def _hint_family(device: str) -> Optional[str]:
    d = (device or "").lower()
    if "watch" in d:
        return "watch"
    if "ipad" in d or d in ("pad", "tablet"):
        return "ipad"
    if "iphone" in d or d == "phone":
        return "iphone"
    if "mac" in d:
        return "mac"
    if "tv" in d:
        return "apple_tv"
    if "vision" in d:
        return "vision_pro"
    return None


# An entry is (name, width, height, format_or_None, has_alpha, device_hint_or_None).
Entry = Tuple[str, int, int, Optional[str], bool, Optional[str]]


def _file_entries(files: List[Path]) -> Tuple[List[Entry], List[Dict]]:
    entries, findings = [], []
    for p in files:
        info = image_size(p)
        if not info:
            findings.append({"severity": "high", "file": p.name, "message": "Not a PNG/JPEG or unreadable."})
            continue
        w, h, fmt, alpha = info
        entries.append((p.name, w, h, fmt, alpha, None))
    return entries, findings


def check_ios_entries(entries: List[Entry], icon_info: Optional[Tuple] = None, icon_name: str = "icon",
                      source: str = "files") -> Dict:
    findings, groups = [], defaultdict(list)
    for name, w, h, fmt, alpha, hint in entries:
        if alpha:
            findings.append({"severity": "high", "file": name,
                             "message": "Screenshot has an alpha channel; App Store Connect rejects transparency."})
        cls = classify_ios(w, h)
        hint_fam = _hint_family(hint) if hint else None
        if cls and hint_fam and ios_family(cls) != hint_fam:
            cls = None  # same pixels as another device class; trust the store's device label
        if not cls:
            if hint_fam and source == "manifest":
                cls = hint_fam if hint_fam != "iphone" else "iphone_other"
                findings.append({"severity": "low", "file": name,
                                 "message": f"{w}x{h} ({hint}) is not in the screenshot size table; "
                                            "check it against Apple's current specifications."})
            else:
                findings.append({"severity": "critical", "file": name,
                                 "message": f"{w}x{h} is not an accepted App Store screenshot size."})
                continue
        groups[cls].append({"file": name, "size": f"{w}x{h}", "orientation": "portrait" if h > w else "landscape"})
    for cls, items in groups.items():
        fam = ios_family(cls)
        if len(items) > IOS_MAX_SCREENSHOTS:
            findings.append({"severity": "high", "group": cls,
                             "message": f"{len(items)} screenshots; App Store accepts up to 10 per size."})
        if fam == "iphone" and len(items) < 5:
            findings.append({"severity": "medium", "group": cls,
                             "message": f"Only {len(items)} screenshots for {cls}. Use at least 5-8 so every key "
                                        "benefit gets a frame; the first 3 show in iPhone search results."})
        elif fam == "ipad" and len(items) < 3:
            findings.append({"severity": "low", "group": cls,
                             "message": f"Only {len(items)} iPad screenshots for {cls}. iPad shoppers see the iPad "
                                        "set on the product page and in iPad search; show 3-5+ frames of the real "
                                        "iPad layout (not scaled-up iPhone screens)."})
        # watch / mac / tv / vision: only the 1-10 count and the accepted sizes apply
        orients = {i["orientation"] for i in items}
        if fam in ("iphone", "ipad") and len(orients) > 1:
            findings.append({"severity": "low", "group": cls,
                             "message": "Mixed orientations. Search results show the first frames; keep one "
                                        "orientation unless the app is landscape-first (games)."})
    iphone_sets = [k for k in groups if ios_family(k) == "iphone"]
    modern = ("iphone_6.9", "iphone_6.5", "iphone_6.3", "iphone_6.1")
    if groups and not iphone_sets and source == "files":
        findings.append({"severity": "info", "message": "No iPhone screenshots in this folder (ok if this is an "
                         "iPad-, Watch- or Mac-only set)."})
    elif iphone_sets and not any(k in modern for k in iphone_sets):
        findings.append({"severity": "critical", "message": "No modern iPhone set (6.9\", 6.5\", 6.3\" or 6.1\"). "
                         "App Store Connect requires a 6.9\" set, or a 6.5\" set as the fallback; older 5.5\"/4.7\" "
                         "sets alone no longer satisfy the requirement. Verify in App Store Connect."})
    elif iphone_sets and "iphone_6.9" not in iphone_sets:
        if "iphone_6.5" in iphone_sets:
            findings.append({"severity": "low", "message": "6.5\" set used as the iPhone fallback (accepted). Add a "
                             "6.9\" (1320x2868) set so the largest iPhones get native-resolution frames."})
        else:
            findings.append({"severity": "medium", "message": "No 6.9\" (1320x2868) or 6.5\" set. Upload the "
                             "largest size so scaled versions stay sharp on every device; App Store Connect asks "
                             "for 6.9\" (or 6.5\") as the required iPhone size."})
    if iphone_sets and not any(k.startswith("iphone_duo") for k in iphone_sets):
        findings.append({"severity": "info", "message": "No iPhone Duo screenshots. Required from April 2027 for "
                         "apps built with the iOS 27.1 SDK+; supplying them shows a 'made for iPhone Duo' badge."})
    if icon_info is not None:
        if not icon_info:
            findings.append({"severity": "high", "file": icon_name, "message": "Icon unreadable."})
        else:
            w, h, fmt, alpha = icon_info
            if (w, h) != (1024, 1024):
                findings.append({"severity": "critical", "file": icon_name,
                                 "message": f"Marketing icon is {w}x{h}; must be 1024x1024."})
            if alpha:
                findings.append({"severity": "high", "file": icon_name,
                                 "message": "Icon PNG has an alpha channel. App Store icons must be opaque "
                                            "(no transparency) or upload is rejected."})
    return {"platform": "ios", "source": source, "groups": {k: len(v) for k, v in groups.items()},
            "findings": findings}


def check_ios(files: List[Path], icon: Optional[Path]) -> Dict:
    entries, pre = _file_entries(files)
    res = check_ios_entries(entries, image_size(icon) if icon else None, icon.name if icon else "icon")
    res["findings"] = pre + res["findings"]
    return res


def load_manifest(path: Union[str, Path]) -> List[Dict]:
    """[{device, width, height}] from a manifest file or a `store_fetch.py ios-page` JSON."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("screenshots"), dict):
        out = []
        for device, entry in data["screenshots"].items():
            for s in (entry or {}).get("screenshots", []):
                out.append({"device": device, "width": s.get("width"), "height": s.get("height")})
        return out
    if isinstance(data, dict):
        data = data.get("media") or data.get("items") or []
    if not isinstance(data, list):
        raise ValueError("manifest must be a list of {device, width, height}")
    return data


def manifest_entries(items: List[Dict]) -> List[Entry]:
    out, idx = [], defaultdict(int)
    for it in items:
        try:
            w, h = int(it["width"]), int(it["height"])
        except (KeyError, TypeError, ValueError):
            continue
        dev = str(it.get("device") or "unknown")
        idx[dev] += 1
        out.append((it.get("name") or f"{dev}#{idx[dev]}", w, h, it.get("format"), bool(it.get("alpha")), dev))
    return out


ANDROID_DEVICE_DIRS = {
    "phone": "phoneScreenshots", "phonescreenshots": "phoneScreenshots",
    "tablet7": "sevenInchScreenshots", "seveninch": "sevenInchScreenshots", "seveninchscreenshots": "sevenInchScreenshots",
    "tablet": "tenInchScreenshots", "tablet10": "tenInchScreenshots", "teninch": "tenInchScreenshots",
    "teninchscreenshots": "tenInchScreenshots",
    "tv": "tvScreenshots", "tvscreenshots": "tvScreenshots",
    "wear": "wearScreenshots", "wearscreenshots": "wearScreenshots",
    "foldable": "foldableScreenshots", "foldablescreenshots": "foldableScreenshots",
}
ANDROID_SUBS = ("phoneScreenshots", "sevenInchScreenshots", "tenInchScreenshots", "tvScreenshots",
                "wearScreenshots")


def check_android_entries(subs: Dict[str, List[Tuple[str, int, int, Optional[str], bool, int]]],
                          icon: Optional[Tuple] = None, feature: Optional[Tuple] = None,
                          source: str = "files") -> Dict:
    """subs: {subdir: [(name, w, h, fmt, alpha, size_bytes)]}; icon/feature: (name, info, size_bytes)."""
    findings, summary = [], {}
    if icon:
        name, info, nbytes = icon
        if info:
            w, h, fmt, alpha = info
            if alpha:
                findings.append({"severity": "low", "file": name,
                                 "message": "Icon has an alpha channel. Use an opaque full-square background: "
                                            "transparent pixels show the Play UI color and Play applies its own mask."})
            if (w, h) != (512, 512) or fmt != "png":
                findings.append({"severity": "critical", "file": name,
                                 "message": f"Play icon must be 512x512 PNG (32-bit), got {w}x{h} {fmt}."})
            if nbytes > 1024 * 1024:
                findings.append({"severity": "critical", "file": name, "message": "Icon larger than 1 MB."})
    elif source == "files":
        findings.append({"severity": "info", "message": "No icon.(png) found in images dir (ok if managed in Console)."})
    if feature:
        name, info, _ = feature
        if info and (info[0], info[1]) != (1024, 500):
            findings.append({"severity": "critical", "file": name,
                             "message": f"Feature graphic must be 1024x500, got {info[0]}x{info[1]}."})
        if info and info[3]:
            findings.append({"severity": "high", "file": name,
                             "message": "Feature graphic has alpha; use JPEG or 24-bit PNG without transparency."})
    elif source == "files":
        findings.append({"severity": "high", "message": "No featureGraphic found. It's required to publish, shown "
                         "atop the listing when you have a promo video, and used in featuring placements."})
    for sub in ANDROID_SUBS:
        files = subs.get(sub, [])
        summary[sub] = len(files)
        if sub == "phoneScreenshots":
            if len(files) < 2:
                findings.append({"severity": "critical", "group": sub, "message": "Play requires at least 2 screenshots."})
            elif len(files) < 4:
                findings.append({"severity": "high", "group": sub,
                                 "message": "Fewer than 4 phone screenshots. Google recommends at least 4 at "
                                            "1080px+ for eligibility in recommendations and featured formats."})
        if len(files) > 8:
            findings.append({"severity": "high", "group": sub, "message": f"{len(files)} files; max 8 per device type."})
        for name, w, h, fmt, alpha, nbytes in files:
            lo, hi = min(w, h), max(w, h)
            if lo < 320 or hi > 3840:
                findings.append({"severity": "critical", "file": f"{sub}/{name}",
                                 "message": f"{w}x{h}: each side must be 320-3840 px."})
            if hi > 2.3 * lo:
                findings.append({"severity": "critical", "file": f"{sub}/{name}",
                                 "message": f"{w}x{h}: long side can't be more than 2.3x the short side."})
            if alpha:
                findings.append({"severity": "high", "file": f"{sub}/{name}",
                                 "message": "Screenshot has an alpha channel; Play accepts JPEG or 24-bit PNG (no alpha)."})
            if sub == "phoneScreenshots" and lo < 1080:
                findings.append({"severity": "medium", "file": f"{sub}/{name}",
                                 "message": f"{w}x{h}: under 1080px on the short side; not eligible for "
                                            "promotional formats. Export at 1080x1920 or higher."})
            if nbytes > 8 * 1024 * 1024:
                findings.append({"severity": "critical", "file": f"{sub}/{name}", "message": "Over 8 MB."})
    if not subs.get("foldableScreenshots"):
        findings.append({"severity": "medium", "message": "No foldable screenshots (1:1, 4:3, 10:16). Google requires "
                         "3 foldable screenshots for new apps and listing updates from April 2027; phone-only "
                         "listings can look stretched on large screens."})
    if summary.get("tenInchScreenshots", 0) == 0 and summary.get("sevenInchScreenshots", 0) == 0:
        findings.append({"severity": "medium", "message": "No tablet screenshots. Without them the app is less "
                         "visible on tablets/Chromebooks and in large-screen featuring."})
    return {"platform": "android", "source": source, "counts": summary, "findings": findings}


def check_android(root: Path) -> Dict:
    def one(p: Optional[Path]):
        return (p.name, image_size(p), p.stat().st_size) if p else None

    icon = next(iter(sorted(root.glob("icon.*"))), None)
    feature = next(iter(sorted(root.glob("featureGraphic.*"))), None)
    subs: Dict[str, List] = {}
    for sub in ANDROID_SUBS + ("foldableScreenshots",):
        d = root / sub
        if not d.is_dir():
            continue
        rows = []
        for p in sorted(x for x in d.glob("*") if x.suffix.lower() in (".png", ".jpg", ".jpeg")):
            info = image_size(p)
            if info:
                rows.append((p.name, info[0], info[1], info[2], info[3], p.stat().st_size))
            else:
                rows.append((p.name, 0, 0, None, False, p.stat().st_size))
        subs[sub] = [r for r in rows if r[1]]
        if sub == "foldableScreenshots":
            subs[sub] = subs[sub] or [("dir", 1, 1, None, False, 0)]  # dir exists: count as provided
    return check_android_entries(subs, one(icon), one(feature), "files")


def check_android_manifest(items: List[Dict]) -> Dict:
    subs: Dict[str, List] = defaultdict(list)
    feature = icon = None
    unknown = []
    for it in items:
        dev = str(it.get("device") or "").replace("_", "").replace("-", "").lower()
        try:
            w, h = int(it["width"]), int(it["height"])
        except (KeyError, TypeError, ValueError):
            continue
        name = it.get("name") or f"{dev or 'unknown'}#{len(subs[ANDROID_DEVICE_DIRS.get(dev, dev)]) + 1}"
        if dev in ("featuregraphic", "feature"):
            feature = (name, (w, h, it.get("format") or "png", bool(it.get("alpha"))), 0)
        elif dev == "icon":
            icon = (name, (w, h, it.get("format") or "png", bool(it.get("alpha"))), 0)
        elif dev in ANDROID_DEVICE_DIRS:
            subs[ANDROID_DEVICE_DIRS[dev]].append((name, w, h, it.get("format"), bool(it.get("alpha")), 0))
        else:
            unknown.append(dev)
    res = check_android_entries(subs, icon, feature, "manifest")
    if unknown:
        res["findings"].append({"severity": "info", "message": f"Ignored manifest devices: {sorted(set(unknown))}."})
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--platform", choices=["ios", "android"], required=True)
    ap.add_argument("--dir", help="folder with screenshots (fastlane layout on Android)")
    ap.add_argument("--manifest", help="JSON [{device,width,height}] or store_fetch ios-page output; "
                                       "audits the live listing's media without local files")
    ap.add_argument("--icon")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not a.dir and not a.manifest:
        ap.error("one of --dir or --manifest is required")
    if a.manifest:
        try:
            items = load_manifest(a.manifest)
        except (ValueError, OSError) as e:
            emit({"status": "error", "error": str(e), "manifest": a.manifest})
            return 2
        if not items:
            emit({"status": "error", "manifest": a.manifest,
                  "error": "manifest has no screenshot entries (an ios-page JSON needs the 'screenshots' "
                           "block written by store_fetch.py 1.1+; re-run `store_fetch.py ios-page`)"})
            return 2
        if a.platform == "ios":
            icon = Path(a.icon) if a.icon else None
            res = check_ios_entries(manifest_entries(items), image_size(icon) if icon else None,
                                    icon.name if icon else "icon", source="manifest")
        else:
            res = check_android_manifest(items)
        emit(res)
        return 1 if any(f["severity"] == "critical" for f in res["findings"]) else 0
    root = Path(a.dir)
    if a.platform == "ios":
        files = sorted(p for p in root.rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
        res = check_ios(files, Path(a.icon) if a.icon else None)
    else:
        res = check_android(root)
    emit(res)
    return 1 if any(f["severity"] == "critical" for f in res["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
