> 🖥️ **Clean window**: download `local-llm-helper-windows.exe` from Releases and double-click — sidebar Discover / Installed / Chat, 93 models incl. video-editing (Qwen-VL/LLaVA) and video-generation (Wan2.2 etc., via ComfyUI); click Get to deploy an Ollama model in one click (auto-installs Ollama, byte-level realtime progress: downloaded/remaining/speed/ETA, chat right after), 10 languages. Args still run the CLI; `--tk` is the legacy window.

![Window](screenshots/window-discover.png)

🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# Local LLM Helper

Not sure which large model your computer can run? This tool detects your hardware, recommends models that fit, installs Ollama and downloads your pick in one go — then you chat. Zero dependencies, pure Python, UI in 10 languages.

## Quick start

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang en                 # wizard: pick a use case → pick a model → deploy
local-llm-helper --lang en recommend --use code
local-llm-helper --lang en list
local-llm-helper --lang en deploy qwen2.5:14b --yes
```

`--lang` goes before the subcommand; codes: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`. Without `--lang`, the language comes from `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, defaulting to Chinese. Nothing is installed or downloaded without your confirmation (`y` in the wizard, or `--yes`).

Full documentation (model catalog, buying guide, roadmap) is in the [Chinese README](README.md).


## Online updates

The model list updates online from `catalog.json` in this repo (no reinstall for new models), and the app checks GitHub Releases for new versions with one-click download. CLI: `local-llm-helper update`. Hardware is auto-detected on open (CPU/RAM/GPU/VRAM/disk) with a re-detect button and a one-click deploy button for the best-fit model.
