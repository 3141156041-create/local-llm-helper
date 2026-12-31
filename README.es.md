🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · Despliegue de un LLM local con un clic

¿No sabes qué modelo grande puede ejecutar tu computadora? Esta herramienta detecta tu hardware, recomienda los modelos que encajan e instala Ollama y descarga tu elección de una vez. Python puro sin dependencias, interfaz en 10 idiomas.

## Inicio rápido

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang es                 # asistente: uso → modelo → despliegue
local-llm-helper --lang es recommend --use code
local-llm-helper --lang es list
local-llm-helper --lang es deploy qwen2.5:14b --yes
```

`--lang` va antes del subcomando (códigos: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). Sin `--lang`, el idioma se toma de `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`, con chino por defecto. Nada se instala ni se descarga sin tu confirmación (`y` en el asistente o `--yes`).

La documentación completa (catálogo de modelos, guía de elección, hoja de ruta) está en el [README en chino](README.md).
