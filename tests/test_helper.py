import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from local_llm_helper.catalog import CATALOG
from local_llm_helper.hardware import Hardware
from local_llm_helper.recommend import recommend, tier


def hw(ram, vram=0, apple=False):
    return Hardware(os_name="Windows", cpu="test", cpu_cores=8,
                    ram_gb=ram, gpu="test", vram_gb=vram, apple_silicon=apple)


class TestCatalog(unittest.TestCase):
    def test_platforms_covered(self):
        platforms = {m.platform for m in CATALOG}
        for p in ["阿里通义", "深度求索", "Meta", "Google", "微软", "OpenAI", "Mistral AI"]:
            self.assertIn(p, platforms)

    def test_tags_unique(self):
        tags = [m.tag for m in CATALOG]
        self.assertEqual(len(tags), len(set(tags)))


class TestTier(unittest.TestCase):
    def test_8gb_vram_7b_fast(self):
        m = next(m for m in CATALOG if m.tag == "qwen2.5:7b")
        self.assertEqual(tier(m, hw(40, 8)), "fast")

    def test_70b_no_on_16gb(self):
        m = next(m for m in CATALOG if m.tag == "llama3.3:70b")
        self.assertEqual(tier(m, hw(16, 8)), "no")

    def test_14b_ok_on_40gb_ram_8gb_vram(self):
        m = next(m for m in CATALOG if m.tag == "qwen2.5:14b")
        self.assertIn(tier(m, hw(40, 8)), ("fast", "ok"))

    def test_apple_unified_memory(self):
        m = next(m for m in CATALOG if m.tag == "qwen2.5:14b")
        self.assertEqual(tier(m, hw(24, 0, apple=True)), "fast")


class TestRecommend(unittest.TestCase):
    def test_chinese_first_on_legion(self):
        # 拯救者 R9000P：40GB 内存 + 8GB 显存
        picks = recommend(hw(40, 8), "chinese")
        self.assertTrue(picks)
        self.assertIn("chinese", picks[0][0].strengths)

    def test_low_end_only_small(self):
        picks = recommend(hw(8, 0), "general")
        for m, _ in picks:
            self.assertLessEqual(m.params_b, 9)

    def test_code_recommend(self):
        picks = recommend(hw(32, 12), "code")
        self.assertIn("code", picks[0][0].strengths)


if __name__ == "__main__":
    unittest.main()
