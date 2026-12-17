"""Lock in storefront data verified against Apple on 2026-12-17.

Sources:
- Storefront IDs: Apple's store server (MZStore search with X-Apple-Store-Front: <id>,29
  returns meta.storefront {cc, id}); all 175 matched.
- Storefront languages: https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations
  (175 storefronts, 50 localizations; page Last-Modified 2026-12-11).

Run:  python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import aso_common  # noqa: E402
import keywords  # noqa: E402

SF = aso_common.APPLE_STOREFRONTS
LANGS = aso_common.IOS_STOREFRONT_LANGS


class StorefrontIdTests(unittest.TestCase):
    def test_known_ids(self):
        for cc, sid in {"us": "143441", "gb": "143444", "de": "143443", "jp": "143462",
                        "af": "143610", "iq": "143617", "xk": "143624", "zw": "143605",
                        "vn": "143471", "eg": "143516"}.items():
            self.assertEqual(SF[cc], sid, cc)

    def test_count_and_unique(self):
        self.assertEqual(len(SF), 175)
        self.assertEqual(len(set(SF.values())), 175)


class StorefrontLanguageTests(unittest.TestCase):
    def test_covers_every_storefront(self):
        self.assertEqual(set(LANGS), set(SF))

    def test_verified_rows(self):
        expected = {
            "us": ["en-US", "ar", "zh-Hans-CN", "zh-Hant-TW", "fr-FR", "ko-KR", "pt-BR", "ru-RU", "es-MX", "vi"],
            "gb": ["en-GB"],
            "vn": ["en-GB", "vi"],
            "eg": ["en-GB", "ar", "fr-FR"],      # Apple lists Arabic and French
            "uy": ["en-GB", "es-MX"],            # not part of the es-MX-default group
            "bz": ["en-GB", "es-MX"],
            "mx": ["es-MX", "en-GB"],
            "no": ["en-GB", "nb"],
            "lu": ["en-GB", "fr-FR", "de-DE"],
            "ch": ["de-DE", "en-GB", "fr-FR", "it"],
            "ie": ["en-GB"],
        }
        for cc, langs in expected.items():
            self.assertEqual(LANGS[cc], langs, cc)
        for cc in ("sa", "ae", "kw", "qa", "bh", "om", "jo", "iq", "ly", "ye"):
            self.assertEqual(LANGS[cc], ["en-GB", "ar"], cc)
        for cc in ("dz", "lb", "ma", "mr", "tn"):
            self.assertEqual(LANGS[cc], ["en-GB", "ar", "fr-FR"], cc)

    def test_no_duplicate_languages(self):
        for cc, langs in LANGS.items():
            self.assertEqual(len(langs), len(set(langs)), cc)

    def test_every_language_maps_to_asc_locale(self):
        for cc, langs in LANGS.items():
            for lang in langs:
                self.assertIn(aso_common.web_to_asc_locale(lang), aso_common.IOS_LOCALES, (cc, lang))
        self.assertEqual(aso_common.web_to_asc_locale("nb"), "no")
        self.assertEqual(keywords.STOREFRONT_LOCALES["no"], ("en-GB", ["no"]))


class LocalizationDocConsistencyTests(unittest.TestCase):
    """references/localization.md §1 must agree with IOS_STOREFRONT_LANGS."""

    @classmethod
    def setUpClass(cls):
        txt = (ROOT / "references" / "localization.md").read_text(encoding="utf-8")
        cls.section = txt.split("## 1.", 1)[1].split("**Fallbacks", 1)[0]

    def test_no_unverified_label(self):
        self.assertNotIn("Unverified", self.section)

    def test_counts(self):
        self.assertIn("**175 storefronts**", self.section)
        self.assertIn("**50 localizations**", self.section)
        en_gb_only = [cc for cc, l in LANGS.items() if l == ["en-GB"]]
        # United Kingdom has its own row; the rest are the "all other storefronts" row.
        self.assertIn(f"All other storefronts ({len(en_gb_only) - 1},", self.section)

    def test_group_rows(self):
        rows = {line.split("|")[1].strip(): line for line in self.section.splitlines()
                if line.startswith("| ") and not line.startswith("| Storefront")}
        egypt = next(r for k, r in rows.items() if k.startswith("Egypt"))
        self.assertIn("Arabic, French", egypt)
        uy = next(r for k, r in rows.items() if k.startswith("Uruguay"))
        self.assertIn("| English (UK) | Spanish (Mexico) |", uy)
        latam = next(r for k, r in rows.items() if k.startswith("Mexico"))
        n_latam = len([cc for cc, l in LANGS.items() if l == ["es-MX", "en-GB"]])
        self.assertEqual(len(latam.split("|")[1].split(",")), n_latam)
        arabic = next(r for k, r in rows.items() if k.startswith("Saudi Arabia"))
        n_ar = len([cc for cc, l in LANGS.items() if l == ["en-GB", "ar"]])
        self.assertEqual(len(arabic.split("|")[1].split(",")), n_ar)
        fr = next(r for k, r in rows.items() if k.startswith("Benin"))
        n_fr = len([cc for cc, l in LANGS.items() if l == ["en-GB", "fr-FR"]])
        self.assertEqual(len(fr.split("|")[1].split(",")), n_fr)


if __name__ == "__main__":
    unittest.main()
