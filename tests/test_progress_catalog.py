import json
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper import installer, webui
from local_llm_helper.catalog import CATALOG, parse_catalog, model_to_dict


class TestExpandedCatalog(unittest.TestCase):
    def test_at_least_80_models(self):
        self.assertGreaterEqual(len(CATALOG), 80)

    def test_video_models_present(self):
        video = [m for m in CATALOG if "video" in m.strengths]
        self.assertGreaterEqual(len(video), 15)
        tags = {m.tag for m in video}
        self.assertIn("qwen2.5vl:7b", tags)          # 剪辑辅助可一键部署
        comfy = [m for m in video if m.engine == "comfyui"]
        self.assertGreaterEqual(len(comfy), 5)       # 视频生成需 ComfyUI
        self.assertTrue(any(m.tag.startswith("wan") for m in comfy))

    def test_embedding_models_present(self):
        emb = [m for m in CATALOG if "embedding" in m.strengths]
        self.assertGreaterEqual(len(emb), 3)

    def test_catalog_json_roundtrip_with_engine(self):
        data = {"version": "2027-01-02",
                "models": [model_to_dict(m) for m in CATALOG]}
        version, models = parse_catalog(json.loads(json.dumps(data)))
        self.assertEqual(len(models), len(CATALOG))
        self.assertEqual(
            [m.engine for m in models], [m.engine for m in CATALOG])


class TestRealtimeProgress(unittest.TestCase):
    def test_pull_progress_bytes_speed_eta(self):
        t = installer.PullProgress()
        snap = t.update("sha256:a", 4_700_000_000, 1_000_000_000)
        self.assertEqual(snap["downloaded_bytes"], 1_000_000_000)
        self.assertEqual(snap["remaining_bytes"], 3_700_000_000)
        self.assertAlmostEqual(snap["percent"], 21.3, places=1)
        # 第二层加入后汇总
        snap = t.update("sha256:b", 300_000_000, 300_000_000)
        self.assertEqual(snap["total_bytes"], 5_000_000_000)
        self.assertEqual(snap["remaining_bytes"], 3_700_000_000)

    def test_parse_pull_line_bytes(self):
        snap = installer.parse_pull_line(
            "pulling abc:  45% ▕███ ▏ 2.1 GB/4.7 GB  25 MB/s  1m30s")
        self.assertEqual(snap["percent"], 45.0)
        self.assertEqual(snap["downloaded_bytes"], 2_100_000_000)
        self.assertEqual(snap["remaining_bytes"], 2_600_000_000)
        self.assertEqual(snap["speed_bps"], 25_000_000)
        self.assertAlmostEqual(snap["eta_seconds"], 104.0)

    def test_pull_via_api_streams_snapshots(self):
        lines = [
            json.dumps({"status": "pulling manifest"}).encode() + b"\n",
            json.dumps({"status": "pulling sha256:a", "digest": "sha256:a",
                        "total": 1000, "completed": 250}).encode() + b"\n",
            json.dumps({"status": "pulling sha256:a", "digest": "sha256:a",
                        "total": 1000, "completed": 1000}).encode() + b"\n",
            json.dumps({"status": "success"}).encode() + b"\n",
        ]
        resp = unittest.mock.Mock()
        resp.readline.side_effect = lines + [b""]
        snaps = []
        with unittest.mock.patch.object(installer.urllib.request,
                                        "urlopen", return_value=resp):
            ok, msg, saw = installer.pull_via_api(
                "qwen2.5:7b", "http://127.0.0.1:11434", snaps.append)
        self.assertTrue(ok)
        self.assertTrue(saw)
        self.assertEqual(snaps[1]["downloaded_bytes"], 250)
        self.assertEqual(snaps[1]["remaining_bytes"], 750)
        self.assertEqual(snaps[-1]["percent"], 100.0)

    def test_deploy_job_has_byte_fields(self):
        job = {"id": "p", "tag": "qwen2.5:7b", "status": "running",
               "progress": 0, "message": ""}

        def fake_pull(tag, api, on_progress, register_resp=None):
            on_progress({"percent": 45.0, "downloaded_bytes": 2_100_000_000,
                         "total_bytes": 4_700_000_000,
                         "remaining_bytes": 2_600_000_000,
                         "speed_bps": 25_000_000, "eta_seconds": 104,
                         "elapsed_seconds": 84, "stage": "pulling"})
            return True, "", True

        with unittest.mock.patch.object(webui.installer, "ollama_installed",
                                        return_value=True), \
             unittest.mock.patch.object(webui, "installed_tags",
                                        return_value=[]), \
             unittest.mock.patch.object(webui, "ensure_serve",
                                        return_value=True), \
             unittest.mock.patch.object(webui.installer, "pull_via_api",
                                        side_effect=fake_pull):
            webui._deploy_worker(job, "qwen2.5:7b", "zh-CN")
        self.assertEqual(job["status"], "done")
        self.assertEqual(job["progress"], 100)
        self.assertEqual(job["downloaded_bytes"], 2_100_000_000)
        self.assertEqual(job["remaining_bytes"], 0)

    def test_deploy_comfyui_model_not_pulled_via_ollama(self):
        job = {"id": "c", "tag": "wan2.2:5b", "status": "running",
               "progress": 0, "message": ""}
        webui._deploy_worker(job, "wan2.2:5b", "zh-CN")
        self.assertEqual(job["status"], "error")
        self.assertIn("ComfyUI", job["message"])


if __name__ == "__main__":
    unittest.main()
