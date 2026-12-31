import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper import hardware, installer


class TestWindowsParse(unittest.TestCase):
    PAYLOAD = json.dumps({
        "cpu": "13th Gen Intel(R) Core(TM) i7-13700H",
        "cores": 20, "ram": 39.7, "model": "LENOVO 82X6",
        "gpu": [{"name": "Intel(R) UHD Graphics", "ram": 1073741824},
                {"name": "NVIDIA GeForce RTX 4060 Laptop GPU",
                 "ram": 4294967295},
                {"name": "Microsoft Basic Display Adapter", "ram": 0}]})

    def test_parse_and_pick_discrete(self):
        data = hardware.parse_windows_json(
            self.PAYLOAD,
            registry_vram={"nvidia geforce rtx 4060 laptop gpu": 8.0})
        self.assertEqual(data["cpu"], "13th Gen Intel Core i7-13700H")
        self.assertEqual(data["cores"], 20)
        self.assertAlmostEqual(data["ram_gb"], 39.7)
        name, vram = hardware.pick_gpu(data["gpus"])
        self.assertIn("RTX 4060", name)
        self.assertEqual(vram, 8.0)  # registry, not wrapped AdapterRAM

    def test_adapter_ram_wrap_not_trusted(self):
        data = hardware.parse_windows_json(self.PAYLOAD)
        rtx = [v for n, v in data["gpus"] if "RTX" in n][0]
        self.assertEqual(rtx, 0.0)

    def test_garbage_payload(self):
        data = hardware.parse_windows_json("not json �")
        self.assertEqual(data["cpu"], "")
        self.assertEqual(data["gpus"], [])

    def test_pick_gpu_virtual_only(self):
        name, _ = hardware.pick_gpu([("VMware SVGA 3D", 0.0)])
        self.assertIn("VMware", name)
        self.assertEqual(hardware.pick_gpu([])[0], "未检测到独显")

    def test_detect_this_machine(self):
        hw = hardware.detect()
        self.assertTrue(hw.cpu)
        self.assertGreater(hw.ram_gb, 0)
        self.assertGreater(hw.disk_free_gb, 0)
        self.assertTrue(hw.detected)


class TestFindOllama(unittest.TestCase):
    def test_candidates_cover_windows_install_dir(self):
        import os
        import unittest.mock
        with unittest.mock.patch.dict(
                os.environ, {"LOCALAPPDATA": r"C:\Users\x\AppData\Local"}), \
             unittest.mock.patch.object(installer.platform, "system",
                                        return_value="Windows"):
            paths = installer.ollama_candidates()
        self.assertTrue(any("Programs" in p and p.endswith("ollama.exe")
                            for p in paths))

    def test_find_falls_back_to_known_path(self):
        import os
        import tempfile
        import unittest.mock
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "ollama"
            exe.write_text("#!/bin/sh\n")
            with unittest.mock.patch.object(installer.shutil, "which",
                                            return_value=None), \
                 unittest.mock.patch.object(
                     installer, "ollama_candidates",
                     return_value=[str(exe)]):
                self.assertEqual(installer.find_ollama(), str(exe))
                self.assertTrue(installer.ollama_installed())

    def test_winget_silent_with_agreements(self):
        import unittest.mock
        with unittest.mock.patch.object(installer.platform, "system",
                                        return_value="Windows"), \
             unittest.mock.patch.object(installer.shutil, "which",
                                        return_value="winget"):
            _, cmd = installer.install_command("en")
        self.assertIn("--silent", cmd)
        self.assertIn("--accept-package-agreements", cmd)
        self.assertIn("--accept-source-agreements", cmd)


if __name__ == "__main__":
    unittest.main()
