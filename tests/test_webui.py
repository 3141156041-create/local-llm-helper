import json
import sys
import threading
import unittest
import unittest.mock
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper import webui
from local_llm_helper.app_html import UI
from local_llm_helper.i18n import LANGS


class TestPage(unittest.TestCase):
    def test_ten_langs_same_keys(self):
        self.assertEqual(sorted(UI), sorted(LANGS))
        base = set(UI["zh-CN"])
        for lang in LANGS:
            self.assertEqual(set(UI[lang]), base, lang)
            for key, text in UI[lang].items():
                self.assertTrue(text.strip(), f"{lang}:{key}")

    def test_clean_minimal_no_flashy(self):
        html = webui.render_html()
        for token in ("prefers-color-scheme", "#f5f5f7", "confirmDeploy",
                      "/api/deploy", "/api/chat", "nav_discover"):
            self.assertIn(token, html)
        for banned in ("linear-gradient", "backdrop-filter", "App Store",
                       "苹果商店", "Mac App"):
            self.assertNotIn(banned, html)

    def test_icon_embedded(self):
        self.assertIn("#8b5cf6", webui.render_html())


class TestApi(unittest.TestCase):
    def test_state_payload(self):
        data = webui.state_payload("en")
        self.assertGreaterEqual(len(data["models"]), 20)
        self.assertIn("hardware", data)
        for m in data["models"]:
            self.assertIn(m["tier"], ("fast", "ok", "no"))

    def test_tag_validation(self):
        self.assertTrue(webui.valid_tag("qwen2.5:14b"))
        self.assertFalse(webui.valid_tag("-rf"))
        self.assertFalse(webui.valid_tag("a; rm -rf /"))
        self.assertFalse(webui.valid_tag(""))

    def test_deploy_job_mocked(self):
        job = {"id": "x", "tag": "qwen2.5:7b", "status": "running",
               "progress": 0, "message": ""}
        fake = unittest.mock.Mock()
        fake.stdout.read.side_effect = [b"pulling 42%\r", b"success\n", b""]
        fake.wait.return_value = 0
        fake.returncode = 0
        with unittest.mock.patch.object(webui.installer, "ollama_installed",
                                        return_value=True), \
             unittest.mock.patch.object(webui, "installed_tags",
                                        return_value=[]), \
             unittest.mock.patch.object(webui, "ensure_serve",
                                        return_value=True), \
             unittest.mock.patch.object(
                 webui.installer, "pull_via_api",
                 return_value=(False, "api down", False)), \
             unittest.mock.patch.object(webui.subprocess, "Popen",
                                        return_value=fake):
            webui._deploy_worker(job, "qwen2.5:7b", "zh-CN")
        self.assertEqual(job["status"], "done")
        self.assertEqual(job["progress"], 100)

    def test_deploy_disk_low_blocked(self):
        job = {"id": "y", "tag": "qwen2.5:32b", "status": "running",
               "progress": 0, "message": ""}
        hw = unittest.mock.Mock(disk_free_gb=1.0)
        with unittest.mock.patch.object(webui, "hardware", return_value=hw):
            webui._deploy_worker(job, "qwen2.5:32b", "zh-CN")
        self.assertEqual(job["status"], "error")
        self.assertIn("磁盘", job["message"])

    def test_deploy_busy_other_tag(self):
        webui._jobs["busy1"] = {"id": "busy1", "tag": "a:1b",
                                "status": "running", "progress": 0,
                                "message": ""}
        try:
            with self.assertRaises(RuntimeError):
                webui.start_deploy("qwen2.5:7b")
        finally:
            webui._jobs.pop("busy1", None)

    def test_state_has_update_fields(self):
        data = webui.state_payload("zh-CN")
        self.assertIn("disk_free_gb", data["hardware"])
        self.assertIn("detected", data["hardware"])
        self.assertTrue(data["best_tag"])
        self.assertIn("version", data["catalog"])

    def test_chat_mocked(self):
        resp = unittest.mock.Mock()
        resp.read.return_value = json.dumps(
            {"message": {"content": "你好"}}).encode()
        resp.__enter__ = unittest.mock.Mock(return_value=resp)
        resp.__exit__ = unittest.mock.Mock(return_value=False)
        with unittest.mock.patch.object(webui, "ensure_serve",
                                        return_value=True), \
             unittest.mock.patch.object(webui.urllib.request, "urlopen",
                                        return_value=resp):
            self.assertEqual(webui.chat("qwen2.5:7b", "hi"), "你好")

    def test_server_roundtrip(self):
        srv = webui.make_server()
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            with urllib.request.urlopen(base + "/", timeout=10) as r:
                self.assertEqual(r.status, 200)
            with urllib.request.urlopen(base + "/api/state?lang=ja",
                                        timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertEqual(data["lang"], "ja")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
