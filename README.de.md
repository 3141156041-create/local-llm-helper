
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · Lokales LLM mit einem Klick bereitstellen

Du weißt nicht, welches große Modell dein Rechner ausführen kann? Dieses Tool erkennt deine Hardware, empfiehlt passende Modelle und installiert Ollama samt Modell-Download in einem Schritt. Reines Python ohne Abhängigkeiten, Oberfläche in 10 Sprachen.

## Schnellstart

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang de                 # Assistent: Zweck → Modell → Bereitstellung
local-llm-helper --lang de recommend --use code
local-llm-helper --lang de list
local-llm-helper --lang de deploy qwen2.5:14b --yes
```

`--lang` steht vor dem Unterbefehl (Codes: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). Ohne `--lang` kommt die Sprache aus `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, Standard ist Chinesisch. Ohne deine Bestätigung (`y` im Assistenten oder `--yes`) wird nichts installiert oder heruntergeladen.

Die vollständige Dokumentation (Modellkatalog, Auswahlhilfe, Roadmap) steht in der [chinesischen README](README.md).
