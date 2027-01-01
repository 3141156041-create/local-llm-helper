"""应用名随语言切换：10 语言名字齐全、中文名正确、UI title 随语言变。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from local_llm_helper import gui, webui  # noqa: E402
from local_llm_helper.app_html import HTML  # noqa: E402
from local_llm_helper.i18n import APP_NAMES, LANGS, app_name  # noqa: E402
from local_llm_helper.app_html import UI  # noqa: E402

EXPECTED = ('本地大模型助手', 'Local LLM Helper', 'ローカルLLMアシスタント', '로컬 LLM 도우미', 'Asistente de LLM local', 'Assistant LLM local', 'Lokaler LLM-Assistent', 'Assistente de LLM local', 'Помощник локальной LLM', 'مساعد النموذج المحلي')
UI_LANGS = ('zh-CN', 'en', 'ja', 'ko', 'es', 'fr', 'de', 'pt', 'ru', 'ar')


class TestAppName(unittest.TestCase):
    def test_ten_names_complete(self):
        self.assertEqual(len(LANGS), 10)
        self.assertEqual(APP_NAMES, EXPECTED)
        self.assertTrue(all(isinstance(n, str) and n for n in APP_NAMES))

    def test_chinese_name(self):
        self.assertEqual(APP_NAMES[0], '本地大模型助手')
        self.assertEqual(app_name("zh-CN"), '本地大模型助手')
        self.assertEqual(app_name("zh"), '本地大模型助手')
        self.assertEqual(webui.TITLE, '本地大模型助手')
        self.assertEqual(gui.TITLE, '本地大模型助手')
        self.assertIn("<title>本地大模型助手</title>", HTML)

    def test_app_name_by_lang_and_fallback(self):
        for lang, name in zip(UI_LANGS, EXPECTED):
            self.assertEqual(app_name(lang), name, lang)
        self.assertEqual(app_name("en-US"), EXPECTED[1])
        self.assertEqual(app_name("xx"), EXPECTED[0])
        self.assertEqual(app_name(None), EXPECTED[0])
        self.assertEqual(app_name(""), EXPECTED[0])

    def test_ui_title_follows_language(self):
        self.assertEqual(
            {lang: UI[lang]["title"] for lang in UI_LANGS},
            dict(zip(UI_LANGS, EXPECTED)))
        self.assertIn("document.title", HTML)


if __name__ == "__main__":
    unittest.main()
