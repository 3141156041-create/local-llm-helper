import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper import updates
from local_llm_helper.catalog import CATALOG, parse_catalog


class TestCatalogUpdate(unittest.TestCase):
    def test_bundled_catalog_json_valid(self):
        data = json.loads((Path(__file__).parent.parent
                           / "catalog.json").read_text(encoding="utf-8"))
        version, models = parse_catalog(data)
        self.assertEqual(len(models), len(CATALOG))
        self.assertTrue(version)

    def test_parse_rejects_bad_tag(self):
        with self.assertRaises(Exception):
            parse_catalog({"version": "x", "models": [
                {"name": "Evil", "tag": "a; rm -rf /", "params_b": 1,
                 "size_gb": 1, "min_ram_gb": 1, "min_vram_gb": 1}]})

    def test_update_catalog_online_mocked(self):
        payload = {"version": "2099-01-01", "models": [
            {"name": f"M{i}", "tag": f"m{i}:7b", "platform": "X",
             "params_b": 7, "size_gb": 4, "min_ram_gb": 8,
             "min_vram_gb": 6, "strengths": ["general"], "note": ""}
            for i in range(6)]}
        with tempfile.TemporaryDirectory() as tmp, \
             unittest.mock.patch.object(updates, "_cache_dir",
                                        return_value=Path(tmp)), \
             unittest.mock.patch.object(updates, "_fetch_json",
                                        return_value=payload):
            updates._catalog_cache = None
            result = updates.update_catalog()
            self.assertTrue(result["ok"])
            self.assertEqual(result["count"], 6)
            self.assertTrue(result["changed"])
            version, models, source = updates.current_catalog()
            self.assertEqual((version, source), ("2099-01-01", "online"))
            self.assertEqual(len(models), 6)
        updates._catalog_cache = None

    def test_update_catalog_offline_keeps_current(self):
        with unittest.mock.patch.object(
                updates, "_fetch_json", side_effect=OSError("offline")):
            updates._catalog_cache = None
            result = updates.update_catalog()
            self.assertFalse(result["ok"])
            self.assertGreaterEqual(result["count"], 20)
        updates._catalog_cache = None


class TestSoftwareUpdate(unittest.TestCase):
    def test_version_compare(self):
        self.assertTrue(updates.is_newer("v0.4.0", "0.3.0"))
        self.assertTrue(updates.is_newer("1.0", "0.9.9"))
        self.assertFalse(updates.is_newer("0.3.0", "0.3.0"))
        self.assertFalse(updates.is_newer("0.2.9", "0.3.0"))

    def test_pick_asset_per_os(self):
        assets = [{"name": "local-llm-helper-windows.exe",
                   "browser_download_url": "https://x/win"},
                  {"name": "local-llm-helper-macos.zip",
                   "browser_download_url": "https://x/mac"},
                  {"name": "local-llm-helper-linux",
                   "browser_download_url": "https://x/lin"}]
        self.assertEqual(updates.pick_asset(assets, "Windows")["url"],
                         "https://x/win")
        self.assertEqual(updates.pick_asset(assets, "Darwin")["url"],
                         "https://x/mac")
        self.assertEqual(updates.pick_asset(assets, "Linux")["url"],
                         "https://x/lin")

    def test_check_update_mocked(self):
        payload = {"tag_name": "v9.9.9", "html_url": "https://x/rel",
                   "assets": [{"name": "a-windows.exe",
                               "browser_download_url": "https://x/a.exe"}]}
        with unittest.mock.patch.object(updates, "_fetch_json",
                                        return_value=payload):
            info = updates.check_software_update()
        self.assertTrue(info["update"])
        self.assertEqual(info["latest"], "9.9.9")

    def test_check_update_offline_never_raises(self):
        with unittest.mock.patch.object(
                updates, "_fetch_json", side_effect=OSError("offline")):
            info = updates.check_software_update()
        self.assertFalse(info["update"])
        self.assertTrue(info["error"])


if __name__ == "__main__":
    unittest.main()
