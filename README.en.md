
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · One-click local LLM deployment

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
