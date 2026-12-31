
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · Implantação de LLM local com um clique

Não sabe qual modelo grande o seu computador consegue executar? Esta ferramenta detecta o hardware, recomenda os modelos que cabem e instala o Ollama e baixa a sua escolha de uma vez. Python puro sem dependências, interface em 10 idiomas.

## Início rápido

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang pt                 # assistente: uso → modelo → implantação
local-llm-helper --lang pt recommend --use code
local-llm-helper --lang pt list
local-llm-helper --lang pt deploy qwen2.5:14b --yes
```

`--lang` vem antes do subcomando (códigos: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). Sem `--lang`, o idioma vem de `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, com chinês como padrão. Nada é instalado ou baixado sem a sua confirmação (`y` no assistente ou `--yes`).

A documentação completa (catálogo de modelos, guia de escolha, roteiro) está no [README em chinês](README.md).
