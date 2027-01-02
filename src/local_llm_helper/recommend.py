# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""按硬件给模型分档推荐：全速 / 能跑 / 跑不动。"""
from .catalog import CATALOG
from .hardware import Hardware


def tier(model, hw: Hardware) -> str:
    """fast=全显存全速，ok=内存/部分卸载能跑，no=跑不动。"""
    if hw.effective_vram >= model.min_vram_gb and hw.ram_gb >= 8:
        return "fast"
    # 内存跑：留 4GB 给系统；有独显可部分卸载，放宽一点
    usable_ram = hw.ram_gb - 4 + (hw.vram_gb if not hw.apple_silicon else 0)
    if usable_ram >= model.size_gb and hw.ram_gb >= model.min_ram_gb * 0.75:
        return "ok"
    return "no"


def recommend(hw: Hardware, use_case: str = "general", limit: int = 8, catalog=None):
    """返回 [(model, tier)]，按用途匹配+档位+参数量排序，只含能跑的。"""
    scored = []
    for m in (CATALOG if catalog is None else catalog):
        if getattr(m, "engine", "ollama") != "ollama" and use_case != "video":
            continue  # 视频生成模型不能聊天，不进聊天推荐
        if use_case != "embedding" and m.strengths == ("embedding",):
            continue
        t = tier(m, hw)
        if t == "no":
            continue
        score = 0
        if use_case in m.strengths:
            score += 100
        if m.strengths and m.strengths[0] == use_case:
            score += 20
        if t == "fast":
            score += 30
        # 各用途的口碑优先：中文 Qwen、推理 DeepSeek
        if use_case == "chinese" and m.platform == "阿里通义":
            score += 15
        if use_case == "reasoning" and m.platform == "深度求索":
            score += 10
        if use_case == "general" and m.platform in (
                "阿里通义", "Meta", "Google", "OpenAI", "深度求索"):
            score += 10
        if use_case == "video" and getattr(m, "engine", "ollama") == "ollama":
            score += 15  # 可一键部署的视频剪辑辅助优先于需 ComfyUI 的
        score += min(m.params_b, 35)  # 同档越大越好，封顶防70B霸榜
        scored.append((score, m, t))
    scored.sort(key=lambda x: -x[0])
    return [(m, t) for _, m, t in scored[:limit]]


TIER_LABEL = {"fast": "⚡全速（全显存）", "ok": "🐢能跑（内存/部分卸载，较慢）", "no": "❌跑不动"}

# 按语言取档位标签（TIER_LABEL 原常量保留兼容，中文默认）
from .i18n import tier_label  # noqa: E402,F401
