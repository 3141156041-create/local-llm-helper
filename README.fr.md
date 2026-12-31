
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · Déploiement d'un LLM local en un clic

Vous ne savez pas quel grand modèle votre ordinateur peut exécuter ? Cet outil détecte votre matériel, recommande les modèles adaptés, puis installe Ollama et télécharge votre choix en une fois. Python pur sans dépendances, interface en 10 langues.

## Démarrage rapide

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang fr                 # assistant : usage → modèle → déploiement
local-llm-helper --lang fr recommend --use code
local-llm-helper --lang fr list
local-llm-helper --lang fr deploy qwen2.5:14b --yes
```

`--lang` se place avant la sous-commande (codes : `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). Sans `--lang`, la langue vient de `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, avec le chinois par défaut. Rien n'est installé ni téléchargé sans votre confirmation (`y` dans l'assistant ou `--yes`).

La documentation complète (catalogue de modèles, guide de choix, feuille de route) se trouve dans le [README en chinois](README.md).
