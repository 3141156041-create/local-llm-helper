# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""各大平台开源模型库（Ollama 官方库 tag，Q4 量化体积为约数）。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Model:
    name: str          # 显示名
    tag: str           # ollama pull 的 tag
    platform: str      # 出品平台
    params_b: float    # 参数量（B）
    size_gb: float     # Q4 下载体积约 GB
    min_ram_gb: float  # 纯内存跑的最低内存
    min_vram_gb: float # 全显存跑的最低显存
    strengths: tuple   # chinese/code/reasoning/general/vision
    note: str


CATALOG = [
    # 阿里 Qwen —— 中文最强梯队
    Model("Qwen2.5 7B", "qwen2.5:7b", "阿里通义", 7.6, 4.7, 8, 6, ("chinese", "general", "code"), "中文写作/日常首选，8GB显存全速"),
    Model("Qwen2.5 14B", "qwen2.5:14b", "阿里通义", 14.8, 9.0, 16, 10, ("chinese", "general", "code"), "中文质量明显升级，16GB内存可跑"),
    Model("Qwen2.5 32B", "qwen2.5:32b", "阿里通义", 32.5, 20.0, 32, 22, ("chinese", "code", "reasoning"), "中文旗舰级，32GB+内存"),
    Model("Qwen2.5-Coder 7B", "qwen2.5-coder:7b", "阿里通义", 7.6, 4.7, 8, 6, ("code",), "写代码专用小钢炮"),
    Model("Qwen2.5-Coder 14B", "qwen2.5-coder:14b", "阿里通义", 14.8, 9.0, 16, 10, ("code",), "代码质量对标更大模型"),
    Model("Qwen3 8B", "qwen3:8b", "阿里通义", 8.2, 5.2, 8, 6, ("chinese", "reasoning", "general"), "新一代，带思考模式"),
    Model("Qwen3 14B", "qwen3:14b", "阿里通义", 14.8, 9.3, 16, 10, ("chinese", "reasoning", "code"), "思考+中文均衡"),
    # DeepSeek —— 推理
    Model("DeepSeek-R1 蒸馏 7B", "deepseek-r1:7b", "深度求索", 7.6, 4.7, 8, 6, ("reasoning", "chinese"), "入门推理，数学逻辑好"),
    Model("DeepSeek-R1 蒸馏 14B", "deepseek-r1:14b", "深度求索", 14.8, 9.0, 16, 10, ("reasoning", "chinese"), "推理甜点档"),
    Model("DeepSeek-R1 蒸馏 32B", "deepseek-r1:32b", "深度求索", 32.8, 20.0, 32, 22, ("reasoning", "code"), "本地推理天花板之一"),
    # Meta Llama
    Model("Llama 3.2 3B", "llama3.2:3b", "Meta", 3.2, 2.0, 4, 3, ("general",), "低配电脑/核显也能跑"),
    Model("Llama 3.1 8B", "llama3.1:8b", "Meta", 8.0, 4.9, 8, 6, ("general", "code"), "英文生态最全"),
    Model("Llama 3.3 70B", "llama3.3:70b", "Meta", 70.6, 43.0, 64, 44, ("general", "reasoning", "code"), "需64GB内存或双卡"),
    # Google Gemma
    Model("Gemma 3 4B", "gemma3:4b", "Google", 4.3, 3.3, 6, 4, ("general", "vision", "chinese"), "带看图能力，小巧"),
    Model("Gemma 3 12B", "gemma3:12b", "Google", 12.2, 8.1, 16, 9, ("general", "vision", "chinese"), "多模态均衡档"),
    Model("Gemma 3 27B", "gemma3:27b", "Google", 27.4, 17.0, 32, 19, ("general", "vision", "reasoning"), "多模态旗舰"),
    # Microsoft Phi
    Model("Phi-4 14B", "phi4:14b", "微软", 14.7, 9.1, 16, 10, ("reasoning", "code"), "小参数高推理，数学强"),
    Model("Phi-4-mini 3.8B", "phi4-mini:3.8b", "微软", 3.8, 2.5, 6, 4, ("reasoning", "general"), "低配推理之选"),
    # OpenAI gpt-oss
    Model("gpt-oss 20B", "gpt-oss:20b", "OpenAI", 20.9, 14.0, 24, 15, ("reasoning", "code", "general"), "OpenAI开源，MoE推理快"),
    Model("gpt-oss 120B", "gpt-oss:120b", "OpenAI", 116.8, 65.0, 96, 66, ("reasoning", "code"), "需大内存工作站"),
    # Mistral
    Model("Mistral 7B", "mistral:7b", "Mistral AI", 7.2, 4.1, 8, 6, ("general", "code"), "欧洲老牌，速度快"),
    Model("Mistral Small 24B", "mistral-small:24b", "Mistral AI", 24.0, 14.0, 24, 16, ("general", "code", "reasoning"), "24B档全能"),
    # 其他
    Model("GLM-4 9B", "glm4:9b", "智谱", 9.4, 5.5, 10, 7, ("chinese", "general"), "国产中文，对话自然"),
    Model("Yi 9B", "yi:9b", "零一万物", 8.8, 5.0, 10, 7, ("chinese", "general"), "中文长文本"),
]

USE_CASES = {
    "chinese": "中文写作/聊天",
    "code": "写代码",
    "reasoning": "推理/数学/逻辑",
    "general": "通用助手",
    "vision": "看图理解",
}

# 按语言取用途名（USE_CASES 原常量保留兼容，中文默认）
from .i18n import use_case_label  # noqa: E402,F401


# ---- online catalog update: catalog.json in the repo is the source ----
CATALOG_URL = ("https://raw.githubusercontent.com/3141156041-create/"
               "local-llm-helper/main/catalog.json")
CATALOG_VERSION = "2026-12-31"


def model_to_dict(m):
    return {"name": m.name, "tag": m.tag, "platform": m.platform,
            "params_b": m.params_b, "size_gb": m.size_gb,
            "min_ram_gb": m.min_ram_gb, "min_vram_gb": m.min_vram_gb,
            "strengths": list(m.strengths), "note": m.note}


def model_from_dict(d):
    """Validate one remote catalog entry; raise ValueError if malformed."""
    import re
    tag = str(d["tag"])
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._\-/]*(:[A-Za-z0-9._\-]+)?$",
                    tag) or ".." in tag:
        raise ValueError(f"bad tag {tag!r}")
    strengths = tuple(s for s in d.get("strengths", [])
                      if s in ("chinese", "code", "reasoning", "general",
                                "vision")) or ("general",)
    return Model(name=str(d["name"])[:80], tag=tag,
                 platform=str(d.get("platform", ""))[:40],
                 params_b=float(d["params_b"]), size_gb=float(d["size_gb"]),
                 min_ram_gb=float(d["min_ram_gb"]),
                 min_vram_gb=float(d["min_vram_gb"]),
                 strengths=strengths, note=str(d.get("note", ""))[:200])


def parse_catalog(data):
    """{version, models:[...]} -> (version, [Model]); strict validation."""
    models = [model_from_dict(d) for d in data["models"]]
    if len(models) < 5:
        raise ValueError("catalog too small")
    tags = [m.tag for m in models]
    if len(set(tags)) != len(tags):
        raise ValueError("duplicate tags")
    return str(data.get("version", "")), models
