> 🖥️ **简约窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 双击打开简约窗口——侧边栏选「发现/已部署/聊天」，打开即自动检测硬件并推荐最适合的模型，点「一键部署这个模型」自动装 Ollama、下载、直接聊天；模型列表和软件本身都能在线更新（侧边栏按钮，打开时自动检查），10 大语言。带参数运行仍是原命令行，`--tk` 为旧窗口。

![窗口](screenshots/window-discover.png)

🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# 本地大模型助手

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载 `local-llm-helper-windows.exe`（Windows）/ `local-llm-helper-macos` / `local-llm-helper-linux`，双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：Windows 双击 `start-windows.bat`，macOS 双击 `start-mac.command`，Linux 运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


不知道自己的电脑能跑哪个大模型？这个工具帮你**检测硬件 → 推荐能跑的模型 → 一键安装下载 → 直接聊天**，全程中文向导，零依赖纯 Python。

## 它能做什么

1. **检测硬件**：内存、显存（NVIDIA / 苹果统一内存）、CPU，Windows / macOS / Linux 通用
2. **模型库**：93 个模型，各大平台开源模型一网打尽
   - 阿里通义 Qwen2.5 / Qwen3 / Qwen-Coder / QwQ（中文写作首选，0.5B–72B 全档位）
   - 深度求索 DeepSeek-R1 蒸馏版 / DeepSeek-Coder（推理与代码）
   - Meta Llama 3.1 / 3.2 / 3.3 / 4 Scout、Google Gemma 2/3、微软 Phi-3/4
   - OpenAI gpt-oss、Mistral 全家（Nemo/Codestral/Devstral/Magistral/Large）
   - 智谱 GLM、零一万物 Yi、InternLM、Cohere、Hermes、Granite、Falcon 等
   - **视频剪辑**：Qwen2.5-VL / Qwen3-VL / LLaVA / MiniCPM-V（看画面、写分镜/字幕/脚本，一键部署）
   - **视频生成**：Wan2.2 / FramePack / LTX-Video / CogVideoX / HunyuanVideo（需 ComfyUI 引擎，详情页有安装方法）
   - **知识库向量**：BGE-M3 / Nomic Embed 等（本地检索/RAG）
3. **按硬件推荐**：每个模型标明 ⚡全速（全显存）/ 🐢能跑（内存卸载）/ ❌跑不动，并按用途（中文/代码/推理/通用/看图/视频剪辑生成/知识库）排序
4. **一键部署**：自动安装 [Ollama](https://ollama.com)（Windows winget 静默安装、失败自动下载官方安装包；macOS Homebrew 或官方压缩包；Linux 官方脚本），部署前查磁盘空间，**下载进度字节级实时显示**（百分比、已下载/总大小、还剩多少、实时速度、预计剩余时间），可取消，部署完直接聊天
5. **在线更新**：模型列表从仓库 `catalog.json` 在线拉取（新模型不用重装软件），软件本身查 GitHub Releases 新版并一键下载；命令行 `local-llm-helper update`

## 快速开始

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
python -m local_llm_helper.cli        # 交互式向导（需先 pip install -e . 或设 PYTHONPATH=src）
```

或安装后：

```bash
pip install -e .
local-llm-helper                      # 向导：选用途 → 选模型 → 一键部署
local-llm-helper detect               # 只看硬件
local-llm-helper recommend --use chinese   # 中文用途推荐
local-llm-helper list                 # 全部模型库及本机适配档位
local-llm-helper deploy qwen2.5:14b --yes  # 一键部署指定模型
```

> 所有安装/下载动作都要你确认（向导里选 y，或命令行加 `--yes`），不会偷偷装东西。

界面支持 10 大语言：`local-llm-helper --lang en recommend`（`--lang` 放在子命令前；代码：`zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`）。不加 `--lang` 时按环境变量 `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL` 检测，都没有则默认中文。

## 选型参考

| 你的电脑 | 推荐 |
|---|---|
| 8GB 内存 / 核显 | Llama 3.2 3B、Phi-4-mini、Gemma 3 4B |
| 16GB 内存 + 8GB 显存 | Qwen2.5 7B/14B、DeepSeek-R1 14B |
| 32-40GB 内存 + 8GB 显存 | Qwen2.5 14B/32B、gpt-oss 20B、Phi-4 14B |
| 苹果 M 芯片 24GB+ | Qwen3 14B、Gemma 3 12B（统一内存全速） |
| 64GB+ 内存 | Llama 3.3 70B、DeepSeek-R1 32B |

本地模型不耗任何云端额度，只吃电；数据不出本机。

## 路线图

- [ ] 图形界面向导
- [x] 模型下载字节级实时进度（已下载/剩余/速度/预计时间）
- [ ] 一键配 Open WebUI / 局域网共享
- [ ] 量化档位选择（Q4/Q5/Q8）

## 许可

MIT。模型本身遵循各自开源协议（Qwen/DeepSeek/Llama/Gemma 等），商用前请查对应协议。

## Copyright & License

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create). Licensed under the MIT License (see
`LICENSE`); copyright notice and watermark (`MUSE-WM-078f4c32-14504308`) must be retained.
Name/icon are not licensed under MIT. See `NOTICE.md`; verify integrity
with `python pack_entry.py --verify-integrity`.
