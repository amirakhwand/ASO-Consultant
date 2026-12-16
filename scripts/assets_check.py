#!/usr/bin/env python3
"""Validate store graphic assets (icon, screenshots, feature graphic) by size,
format, count and aspect ratio. Pure standard library: reads PNG/JPEG headers.

  assets_check.py --platform ios     --dir fastlane/screenshots/en-US [--icon AppIcon1024.png]
  assets_check.py --platform android --dir fastlane/metadata/android/en-US/images

Exact pixel sizes come from Apple's "Screenshot specifications" and Google's
"Add preview assets" pages; see references/creatives.md. If Pillow is
installed, the script also flags transparency in the iOS marketing icon.
"""
from __future__ import annotations

import argparse
import struct
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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


def check_ios(files: List[Path], icon: Optional[Path]) -> Dict:
    findings, groups = [], defaultdict(list)
    for p in files:
        info = image_size(p)
        if not info:
            findings.append({"severity": "high", "file": p.name, "message": "Not a PNG/JPEG or unreadable."})
            continue
        w, h, fmt, alpha = info
        if alpha:
            findings.append({"severity": "high", "file": p.name,
                             "message": "Screenshot has an alpha channel; App Store Connect rejects transparency."})
        cls = classify_ios(w, h)
        if not cls:
            findings.append({"severity": "critical", "file": p.name,
                             "message": f"{w}x{h} is not an accepted App Store screenshot size."})
            continue
        groups[cls].append({"file": p.name, "size": f"{w}x{h}", "orientation": "portrait" if h > w else "landscape"})
    for cls, items in groups.items():
        if len(items) > IOS_MAX_SCREENSHOTS:
            findings.append({"severity": "high", "group": cls,
                             "message": f"{len(items)} screenshots; App Store accepts up to 10 per size."})
        if len(items) < 5:
            findings.append({"severity": "medium", "group": cls,
                             "message": f"Only {len(items)} screenshots for {cls}. Use at least 5-8 so every key "
                                        "benefit gets a frame; the first 3 show in search results."})
        orients = {i["orientation"] for i in items}
        if len(orients) > 1:
            findings.append({"severity": "low", "group": cls,
                             "message": "Mixed orientations. Search results show the first frames; keep one "
                                        "orientation unless the app is landscape-first (games)."})
    iphone_sets = [k for k in groups if k.startswith("iphone")]
    if groups and not any(k in ("iphone_6.9", "iphone_6.5", "iphone_6.3", "iphone_6.1") for k in iphone_sets):
        findings.append({"severity": "critical", "message": "No modern iPhone set (Dynamic Island / Face ID sizes). "
                         "App Store Connect requires at least one iPhone set; Apple's Dec 2026 spec names the "
                         "Dynamic Island medium (6.1\"/6.3\") or large (6.9\") sets. Verify in App Store Connect."})
    elif iphone_sets and "iphone_6.9" not in iphone_sets:
        findings.append({"severity": "low", "message": "No 6.9\" (1320x2868) set. Upload the largest size so "
                         "scaled-down versions stay sharp on every device."})
    if iphone_sets and not any(k.startswith("iphone_duo") for k in iphone_sets):
        findings.append({"severity": "info", "message": "No iPhone Duo screenshots. Required from April 2027 for "
                         "apps built with the iOS 27.1 SDK+; supplying them shows a 'made for iPhone Duo' badge."})
    if icon:
        info = image_size(icon)
        if not info:
            findings.append({"severity": "high", "file": icon.name, "message": "Icon unreadable."})
        else:
            w, h, fmt, alpha = info
            if (w, h) != (1024, 1024):
                findings.append({"severity": "critical", "file": icon.name,
                                 "message": f"Marketing icon is {w}x{h}; must be 1024x1024."})
            if alpha:
                findings.append({"severity": "high", "file": icon.name,
                                 "message": "Icon PNG has an alpha channel. App Store icons must be opaque "
                                            "(no transparency) or upload is rejected."})
    return {"platform": "ios", "groups": {k: len(v) for k, v in groups.items()}, "findings": findings}


def check_android(root: Path) -> Dict:
    findings, summary = [], {}
    icon = next(iter(sorted(root.glob("icon.*"))), None)
    feature = next(iter(sorted(root.glob("featureGraphic.*"))), None)
    if icon:
        info = image_size(icon)
        if info:
            w, h, fmt, alpha = info
            if alpha:
                findings.append({"severity": "low", "file": icon.name,
                                 "message": "Icon has an alpha channel. Use an opaque full-square background: "
                                            "transparent pixels show the Play UI color and Play applies its own mask."})
            if (w, h) != (512, 512) or fmt != "png":
                findings.append({"severity": "critical", "file": icon.name,
                                 "message": f"Play icon must be 512x512 PNG (32-bit), got {w}x{h} {fmt}."})
            if icon.stat().st_size > 1024 * 1024:
                findings.append({"severity": "critical", "file": icon.name, "message": "Icon larger than 1 MB."})
    else:
        findings.append({"severity": "info", "message": "No icon.(png) found in images dir (ok if managed in Console)."})
    if feature:
        info = image_size(feature)
        if info and (info[0], info[1]) != (1024, 500):
            findings.append({"severity": "critical", "file": feature.name,
                             "message": f"Feature graphic must be 1024x500, got {info[0]}x{info[1]}."})
        if info and info[3]:
            findings.append({"severity": "high", "file": feature.name,
                             "message": "Feature graphic has alpha; use JPEG or 24-bit PNG without transparency."})
    else:
        findings.append({"severity": "high", "message": "No featureGraphic found. It's required to publish, shown "
                         "atop the listing when you have a promo video, and used in featuring placements."})
    for sub in ("phoneScreenshots", "sevenInchScreenshots", "tenInchScreenshots", "tvScreenshots",
                "wearScreenshots"):
        d = root / sub
        files = sorted([p for p in d.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")]) if d.is_dir() else []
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
        for p in files:
            info = image_size(p)
            if not info:
                continue
            w, h, fmt, alpha = info
            lo, hi = min(w, h), max(w, h)
            if lo < 320 or hi > 3840:
                findings.append({"severity": "critical", "file": f"{sub}/{p.name}",
                                 "message": f"{w}x{h}: each side must be 320-3840 px."})
            if hi > 2.3 * lo:
                findings.append({"severity": "critical", "file": f"{sub}/{p.name}",
                                 "message": f"{w}x{h}: long side can't be more than 2.3x the short side."})
            if alpha:
                findings.append({"severity": "high", "file": f"{sub}/{p.name}",
                                 "message": "Screenshot has an alpha channel; Play accepts JPEG or 24-bit PNG (no alpha)."})
            if sub == "phoneScreenshots" and lo < 1080:
                findings.append({"severity": "medium", "file": f"{sub}/{p.name}",
                                 "message": f"{w}x{h}: under 1080px on the short side; not eligible for "
                                            "promotional formats. Export at 1080x1920 or higher."})
            if p.stat().st_size > 8 * 1024 * 1024:
                findings.append({"severity": "critical", "file": f"{sub}/{p.name}", "message": "Over 8 MB."})
    fold = root / "foldableScreenshots"
    if not fold.is_dir():
        findings.append({"severity": "medium", "message": "No foldable screenshots (1:1, 4:3, 10:16). Google requires "
                         "3 foldable screenshots for new apps and listing updates from April 2027; phone-only "
                         "listings can look stretched on large screens."})
    if summary.get("tenInchScreenshots", 0) == 0 and summary.get("sevenInchScreenshots", 0) == 0:
        findings.append({"severity": "medium", "message": "No tablet screenshots. Without them the app is less "
                         "visible on tablets/Chromebooks and in large-screen featuring."})
    return {"platform": "android", "counts": summary, "findings": findings}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--platform", choices=["ios", "android"], required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--icon")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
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
