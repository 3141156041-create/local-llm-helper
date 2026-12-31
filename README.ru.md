
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · Развёртывание локальной LLM в один клик

Не знаете, какую большую модель потянет ваш компьютер? Этот инструмент определяет оборудование, рекомендует подходящие модели и за один раз устанавливает Ollama и скачивает выбранную модель. Чистый Python без зависимостей, интерфейс на 10 языках.

## Быстрый старт

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang ru                 # мастер: назначение → модель → развёртывание
local-llm-helper --lang ru recommend --use code
local-llm-helper --lang ru list
local-llm-helper --lang ru deploy qwen2.5:14b --yes
```

`--lang` ставится перед подкомандой (коды: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). Без `--lang` язык берётся из `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, по умолчанию — китайский. Без вашего подтверждения (`y` в мастере или `--yes`) ничего не устанавливается и не скачивается.

Полная документация (каталог моделей, руководство по выбору, дорожная карта) — в [китайской README](README.md).
