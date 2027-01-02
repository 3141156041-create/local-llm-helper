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
    strengths: tuple   # chinese/code/reasoning/general/vision/video/embedding
    note: str
    engine: str = "ollama"  # ollama=一键拉取；comfyui=视频生成，需 ComfyUI 引擎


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
    # ---- 扩充：更多尺寸/新一代（Ollama 官方库 tag）----
    Model("Qwen2.5 3B", "qwen2.5:3b", "阿里通义", 3.1, 1.9, 6, 4, ("chinese", "general"), "小内存中文，核显可跑"),
    Model("Qwen2.5 72B", "qwen2.5:72b", "阿里通义", 72.7, 47.0, 64, 48, ("chinese", "code", "reasoning"), "中文旗舰，需64GB+内存"),
    Model("Qwen2.5-Coder 32B", "qwen2.5-coder:32b", "阿里通义", 32.5, 20.0, 32, 22, ("code",), "本地代码天花板档"),
    Model("Qwen3 4B", "qwen3:4b", "阿里通义", 4.0, 2.5, 6, 4, ("chinese", "reasoning", "general"), "小巧带思考，低配首选"),
    Model("Qwen3 30B MoE", "qwen3:30b", "阿里通义", 30.5, 19.0, 32, 20, ("chinese", "reasoning", "code"), "MoE激活3B，速度快质量高"),
    Model("Qwen3 32B", "qwen3:32b", "阿里通义", 32.8, 20.0, 32, 22, ("chinese", "reasoning", "code"), "Qwen3稠密旗舰"),
    Model("Qwen3-Coder 30B", "qwen3-coder:30b", "阿里通义", 30.5, 19.0, 32, 20, ("code", "chinese"), "新一代代码MoE，智能体编程"),
    Model("QwQ 32B", "qwq:32b", "阿里通义", 32.5, 20.0, 32, 22, ("reasoning", "chinese"), "深度思考推理专用"),
    Model("DeepSeek-R1 蒸馏 1.5B", "deepseek-r1:1.5b", "深度求索", 1.5, 1.1, 4, 2, ("reasoning",), "极小推理，任意电脑"),
    Model("DeepSeek-R1 蒸馏 8B", "deepseek-r1:8b", "深度求索", 8.0, 5.2, 8, 6, ("reasoning", "chinese"), "Llama蒸馏推理版"),
    Model("DeepSeek-R1 蒸馏 70B", "deepseek-r1:70b", "深度求索", 70.6, 43.0, 64, 44, ("reasoning", "code"), "本地推理最强档，需大内存"),
    Model("DeepSeek-Coder 6.7B", "deepseek-coder:6.7b", "深度求索", 6.7, 3.8, 8, 5, ("code",), "经典代码模型"),
    Model("DeepSeek-Coder-V2 16B", "deepseek-coder-v2:16b", "深度求索", 15.7, 8.9, 16, 10, ("code", "chinese"), "MoE代码，补全强"),
    Model("Llama 3.2 1B", "llama3.2:1b", "Meta", 1.2, 1.3, 4, 2, ("general",), "最小Llama，老电脑也能跑"),
    Model("Llama 3.1 70B", "llama3.1:70b", "Meta", 70.6, 43.0, 64, 44, ("general", "code", "reasoning"), "英文旗舰，需64GB内存"),
    Model("Llama 4 Scout 109B", "llama4:16x17b", "Meta", 109.0, 67.0, 96, 68, ("general", "vision", "video"), "MoE多模态，需工作站内存"),
    Model("Gemma 3 1B", "gemma3:1b", "Google", 1.0, 0.8, 4, 2, ("general",), "极小通用，秒下载"),
    Model("Gemma 2 9B", "gemma2:9b", "Google", 9.2, 5.4, 10, 7, ("general", "chinese"), "上一代均衡档"),
    Model("Gemma 2 27B", "gemma2:27b", "Google", 27.2, 16.0, 32, 18, ("general", "reasoning"), "上一代旗舰"),
    Model("CodeGemma 7B", "codegemma:7b", "Google", 8.5, 5.0, 8, 6, ("code",), "Google代码补全"),
    Model("Phi-3 3.8B", "phi3:3.8b", "微软", 3.8, 2.2, 6, 4, ("general", "reasoning"), "小参数高智商"),
    Model("Phi-3 14B", "phi3:14b", "微软", 14.0, 7.9, 16, 9, ("reasoning", "code"), "中等推理档"),
    Model("Phi-4-mini推理 3.8B", "phi4-mini-reasoning:3.8b", "微软", 3.8, 3.2, 6, 4, ("reasoning",), "小模型深度推理"),
    Model("Mistral Nemo 12B", "mistral-nemo:12b", "Mistral AI", 12.2, 7.1, 16, 9, ("general", "code", "chinese"), "128K长上下文"),
    Model("Codestral 22B", "codestral:22b", "Mistral AI", 22.2, 13.0, 24, 15, ("code",), "代码生成/补全专用"),
    Model("Devstral 24B", "devstral:24b", "Mistral AI", 23.6, 14.0, 24, 16, ("code",), "智能体写代码专用"),
    Model("Magistral 24B", "magistral:24b", "Mistral AI", 23.6, 14.0, 24, 16, ("reasoning", "general"), "Mistral推理模型"),
    Model("Mistral Large 123B", "mistral-large:123b", "Mistral AI", 123.0, 73.0, 96, 74, ("general", "code", "reasoning"), "欧洲旗舰，需大内存"),
    Model("Yi 34B", "yi:34b", "零一万物", 34.4, 20.0, 32, 22, ("chinese", "general"), "中文大模型档"),
    Model("Yi-Coder 9B", "yi-coder:9b", "零一万物", 8.8, 5.0, 10, 7, ("code", "chinese"), "国产代码模型"),
    Model("InternLM2 7B", "internlm2:7b", "上海人工智能实验室", 7.0, 4.0, 8, 6, ("chinese", "general"), "书生·浦语，中文推理"),
    Model("Command-R 35B", "command-r:35b", "Cohere", 35.0, 20.0, 32, 22, ("general", "reasoning"), "RAG/工具调用强"),
    Model("Aya Expanse 8B", "aya-expanse:8b", "Cohere", 8.0, 4.9, 8, 6, ("general", "chinese"), "多语言专长"),
    Model("Aya Expanse 32B", "aya-expanse:32b", "Cohere", 32.0, 19.0, 32, 21, ("general", "chinese"), "多语言旗舰档"),
    Model("Hermes 3 8B", "hermes3:8b", "Nous Research", 8.0, 4.7, 8, 6, ("general", "reasoning"), "指令跟随/角色扮演好"),
    Model("Hermes 3 70B", "hermes3:70b", "Nous Research", 70.6, 43.0, 64, 44, ("general", "reasoning", "code"), "大号指令模型"),
    Model("Dolphin 3 8B", "dolphin3:8b", "Cognitive Computations", 8.0, 4.9, 8, 6, ("general",), "开放式对话"),
    Model("Granite 3.3 8B", "granite3.3:8b", "IBM", 8.2, 4.9, 8, 6, ("general", "code"), "企业级开源，工具调用"),
    Model("Falcon 3 10B", "falcon3:10b", "TII", 10.0, 6.3, 12, 8, ("general", "code"), "阿联酋开源模型"),
    Model("EXAONE 3.5 7.8B", "exaone3.5:7.8b", "LG", 7.8, 4.8, 8, 6, ("general", "chinese"), "韩国LG出品，多语言"),
    Model("Cogito 14B", "cogito:14b", "Deep Cogito", 14.8, 9.0, 16, 10, ("reasoning", "general"), "混合推理，思考可开关"),
    Model("Cogito 32B", "cogito:32b", "Deep Cogito", 32.8, 20.0, 32, 22, ("reasoning", "code"), "大号混合推理"),
    Model("SmolLM2 1.7B", "smollm2:1.7b", "Hugging Face", 1.7, 1.0, 4, 2, ("general",), "极小全能，低配救星"),
    Model("TinyLlama 1.1B", "tinyllama:1.1b", "TinyLlama", 1.1, 0.6, 4, 2, ("general",), "最小模型，练手/测试"),
    Model("Solar 10.7B", "solar:10.7b", "Upstage", 10.7, 6.1, 12, 8, ("general", "reasoning"), "10B档口碑之作"),
    Model("WizardLM2 7B", "wizardlm2:7b", "微软", 7.2, 4.1, 8, 6, ("general", "reasoning"), "复杂指令跟随"),
    Model("StarCoder2 15B", "starcoder2:15b", "BigCode", 15.0, 9.1, 16, 10, ("code",), "600+编程语言"),
    Model("Code Llama 13B", "codellama:13b", "Meta", 13.0, 7.4, 16, 9, ("code",), "经典代码模型"),
    Model("Code Llama 34B", "codellama:34b", "Meta", 34.0, 19.0, 32, 21, ("code",), "大号代码生成"),
    # ---- 视频剪辑辅助（Ollama 可一键部署：看画面/分镜/字幕文案/脚本）----
    Model("Qwen2.5-VL 7B", "qwen2.5vl:7b", "阿里通义", 8.3, 6.0, 10, 7, ("video", "vision", "chinese"), "视频剪辑首选：看画面、写分镜/字幕/脚本"),
    Model("Qwen2.5-VL 3B", "qwen2.5vl:3b", "阿里通义", 3.8, 3.2, 6, 4, ("video", "vision", "chinese"), "轻量视频理解，低配可跑"),
    Model("Qwen2.5-VL 32B", "qwen2.5vl:32b", "阿里通义", 33.0, 21.0, 32, 23, ("video", "vision", "chinese"), "视频理解旗舰，细节最准"),
    Model("Qwen3-VL 8B", "qwen3-vl:8b", "阿里通义", 8.8, 6.1, 10, 7, ("video", "vision", "chinese"), "新一代视频/图片理解"),
    Model("LLaVA 13B", "llava:13b", "LLaVA", 13.0, 8.0, 16, 9, ("video", "vision"), "经典看图/视频帧分析"),
    Model("LLaVA 7B", "llava:7b", "LLaVA", 7.3, 4.7, 8, 6, ("vision", "video"), "入门视觉模型"),
    Model("LLaVA-Llama3 8B", "llava-llama3:8b", "LLaVA", 8.0, 5.5, 8, 6, ("vision", "video"), "Llama3底座视觉版"),
    Model("MiniCPM-V 8B", "minicpm-v:8b", "面壁智能", 8.0, 5.5, 8, 6, ("vision", "video", "chinese"), "国产多模态，OCR强"),
    Model("Llama 3.2 Vision 11B", "llama3.2-vision:11b", "Meta", 10.7, 7.9, 16, 9, ("vision", "video"), "Meta官方视觉模型"),
    Model("Moondream 1.8B", "moondream:1.8b", "Moondream", 1.9, 1.7, 4, 3, ("vision", "video"), "极小看图，任意电脑"),
    # ---- 视频生成大模型（需 ComfyUI 引擎，非 Ollama；点开看安装方法）----
    Model("Wan2.2 文生视频 5B", "wan2.2:5b", "阿里通义", 5.0, 10.0, 16, 8, ("video",), "文生/图生视频，8GB显存可跑（需ComfyUI）", "comfyui"),
    Model("Wan2.2 文生视频 14B", "wan2.2:14b", "阿里通义", 14.0, 28.0, 32, 16, ("video",), "视频生成质量旗舰（需ComfyUI+大显存）", "comfyui"),
    Model("FramePack 视频生成", "framepack:13b", "FramePack", 13.0, 25.0, 32, 6, ("video",), "6GB显存生成长视频（需ComfyUI）", "comfyui"),
    Model("LTX-Video 2B", "ltx-video:2b", "Lightricks", 2.0, 6.0, 16, 8, ("video",), "生成速度最快的视频模型（需ComfyUI）", "comfyui"),
    Model("CogVideoX 5B", "cogvideox:5b", "智谱", 5.0, 11.0, 24, 12, ("video", "chinese"), "国产文生视频（需ComfyUI）", "comfyui"),
    Model("HunyuanVideo 13B", "hunyuan-video:13b", "腾讯混元", 13.0, 25.0, 32, 24, ("video", "chinese"), "腾讯视频生成旗舰（需ComfyUI）", "comfyui"),
    # ---- 向量/知识库（不能聊天，做本地检索/RAG）----
    Model("Nomic Embed", "nomic-embed-text:latest", "Nomic", 0.1, 0.3, 2, 1, ("embedding",), "本地知识库检索，极小"),
    Model("BGE-M3", "bge-m3:latest", "智源研究院", 0.6, 1.2, 4, 2, ("embedding", "chinese"), "中文检索最强档"),
    Model("MXBAI Embed Large", "mxbai-embed-large:latest", "Mixedbread", 0.3, 0.7, 2, 1, ("embedding",), "英文检索高精度"),
    Model("All-MiniLM", "all-minilm:latest", "Sentence Transformers", 0.0, 0.1, 2, 1, ("embedding",), "最小向量模型"),
]

USE_CASES = {
    "chinese": "中文写作/聊天",
    "code": "写代码",
    "reasoning": "推理/数学/逻辑",
    "general": "通用助手",
    "vision": "看图理解",
    "video": "视频剪辑/生成",
    "embedding": "知识库检索",
}

# 按语言取用途名（USE_CASES 原常量保留兼容，中文默认）
from .i18n import use_case_label  # noqa: E402,F401


# ---- online catalog update: catalog.json in the repo is the source ----
CATALOG_URL = ("https://raw.githubusercontent.com/3141156041-create/"
               "local-llm-helper/main/catalog.json")
CATALOG_VERSION = "2027-01-02"


def model_to_dict(m):
    return {"name": m.name, "tag": m.tag, "platform": m.platform,
            "params_b": m.params_b, "size_gb": m.size_gb,
            "min_ram_gb": m.min_ram_gb, "min_vram_gb": m.min_vram_gb,
            "strengths": list(m.strengths), "note": m.note,
            "engine": getattr(m, "engine", "ollama")}


def model_from_dict(d):
    """Validate one remote catalog entry; raise ValueError if malformed."""
    import re
    tag = str(d["tag"])
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._\-/]*(:[A-Za-z0-9._\-]+)?$",
                    tag) or ".." in tag:
        raise ValueError(f"bad tag {tag!r}")
    strengths = tuple(
        s for s in d.get("strengths", [])
        if s in ("chinese", "code", "reasoning", "general",
                 "vision", "video", "embedding")) or ("general",)
    engine = str(d.get("engine", "ollama"))
    if engine not in ("ollama", "comfyui"):
        engine = "ollama"
    return Model(name=str(d["name"])[:80], tag=tag,
                 platform=str(d.get("platform", ""))[:40],
                 params_b=float(d["params_b"]), size_gb=float(d["size_gb"]),
                 min_ram_gb=float(d["min_ram_gb"]),
                 min_vram_gb=float(d["min_vram_gb"]),
                 strengths=strengths, note=str(d.get("note", ""))[:200],
                 engine=engine)


def parse_catalog(data):
    """{version, models:[...]} -> (version, [Model]); strict validation."""
    models = [model_from_dict(d) for d in data["models"]]
    if len(models) < 5:
        raise ValueError("catalog too small")
    tags = [m.tag for m in models]
    if len(set(tags)) != len(tags):
        raise ValueError("duplicate tags")
    return str(data.get("version", "")), models
