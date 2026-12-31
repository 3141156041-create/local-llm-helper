import contextlib
import io
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper.catalog import CATALOG, USE_CASES, use_case_label
from local_llm_helper.cli import main
from local_llm_helper.i18n import (
    LANGS, MODEL_NOTES, TRANSLATIONS, detect_lang, model_note,
    normalize_lang, t, tier_label,
)
from local_llm_helper.recommend import TIER_LABEL
from local_llm_helper.recommend import tier_label as recommend_tier_label


class TestLangs(unittest.TestCase):
    def test_ten_langs(self):
        self.assertEqual(
            LANGS,
            ["zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar"])

    def test_all_keys_in_all_langs(self):
        base = set(TRANSLATIONS["zh-CN"])
        for lang in LANGS:
            self.assertEqual(set(TRANSLATIONS[lang]), base, lang)
            for key, text in TRANSLATIONS[lang].items():
                self.assertTrue(text.strip(), f"{lang}:{key}")


class TestNormalize(unittest.TestCase):
    def test_aliases_and_locale_forms(self):
        cases = {
            "zh": "zh-CN", "zh_CN": "zh-CN", "zh-TW": "zh-CN",
            "cn": "zh-CN", "chinese": "zh-CN",
            "en": "en", "EN": "en", "en_US.UTF-8": "en", "en-GB": "en",
            "ja": "ja", "ja_JP.UTF-8": "ja", "jp": "ja",
            "ko_KR": "ko", "es-419": "es", "fr_FR.UTF-8": "fr",
            "de_DE@euro": "de", "pt-BR": "pt", "ru_RU.UTF-8": "ru",
            "ar_EG": "ar",
        }
        for raw, expected in cases.items():
            self.assertEqual(normalize_lang(raw), expected, raw)

    def test_unknown_falls_back_to_zh(self):
        for raw in (None, "", "C", "POSIX", "xx", "klingon"):
            self.assertEqual(normalize_lang(raw), "zh-CN", repr(raw))


class TestDetectLang(unittest.TestCase):
    def test_priority(self):
        env = {"LOCAL_LLM_HELPER_LANG": "ja", "LANG": "en_US.UTF-8",
               "LC_ALL": "fr_FR.UTF-8"}
        self.assertEqual(detect_lang(env), "ja")
        self.assertEqual(detect_lang({"LANG": "en_US.UTF-8",
                                      "LC_ALL": "fr_FR.UTF-8"}), "en")
        self.assertEqual(detect_lang({"LC_ALL": "fr_FR.UTF-8"}), "fr")

    def test_default_zh(self):
        self.assertEqual(detect_lang({}), "zh-CN")
        self.assertEqual(detect_lang({"LANG": "C.UTF-8"}), "zh-CN")


class TestLabels(unittest.TestCase):
    def test_tier_and_use_case_labels_nonempty_all_langs(self):
        for lang in LANGS:
            for tier_key in ("fast", "ok", "no"):
                self.assertTrue(tier_label(tier_key, lang).strip(),
                                f"{lang}:{tier_key}")
                self.assertEqual(recommend_tier_label(tier_key, lang),
                                 tier_label(tier_key, lang))
            for use_case in USE_CASES:
                self.assertTrue(use_case_label(use_case, lang).strip(),
                                f"{lang}:{use_case}")

    def test_zh_defaults_match_legacy_constants(self):
        for tier_key, label in TIER_LABEL.items():
            self.assertEqual(tier_label(tier_key), label)
        for use_case, label in USE_CASES.items():
            self.assertEqual(use_case_label(use_case), label)

    def test_model_notes_all_langs(self):
        for lang in LANGS:
            for m in CATALOG:
                note = model_note(m.tag, lang, m.note)
                self.assertTrue(note.strip(), f"{lang}:{m.tag}")
                if lang != "zh-CN":
                    self.assertIn(m.tag, MODEL_NOTES[lang], f"{lang}:{m.tag}")

    def test_t_fallback(self):
        self.assertEqual(t("no_such_key", "ja"), "no_such_key")
        self.assertTrue(t("wizard_title", "xx"))


class TestCliLang(unittest.TestCase):
    def test_recommend_japanese(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = main(["--lang", "ja", "recommend",
                       "--ram", "40", "--vram", "8"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertIn("おすすめ", text)          # 日文推荐标题
        self.assertIn("メモリ", text)            # 日文硬件行
        self.assertNotIn("为你推荐", text)        # 不再是中文

    def test_list_english(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = main(["--lang", "en", "list"])
        self.assertEqual(rc, 0)
        self.assertIn("ollama pull", out.getvalue())

    def test_default_still_chinese(self):
        out = io.StringIO()
        with unittest.mock.patch.dict("os.environ", {}, clear=True):
            with contextlib.redirect_stdout(out):
                rc = main(["recommend", "--ram", "40", "--vram", "8"])
        self.assertEqual(rc, 0)
        self.assertIn("为你推荐", out.getvalue())


if __name__ == "__main__":
    unittest.main()
