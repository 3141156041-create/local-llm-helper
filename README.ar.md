
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · نشر نموذج لغوي محلي بنقرة واحدة

لا تعرف أي نموذج لغوي كبير يستطيع حاسوبك تشغيله؟ هذه الأداة تكتشف العتاد، وتوصي بالنماذج المناسبة، ثم تثبّت Ollama وتنزّل النموذج الذي تختاره دفعة واحدة. بايثون خالص بلا تبعيات، وواجهة بعشر لغات.

## البدء السريع

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang ar                 # المعالج: الاستخدام ← النموذج ← النشر
local-llm-helper --lang ar recommend --use code
local-llm-helper --lang ar list
local-llm-helper --lang ar deploy qwen2.5:14b --yes
```

يُوضع `--lang` قبل الأمر الفرعي (الرموز: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). وبدون `--lang` تُؤخذ اللغة من `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`، والافتراضي هو الصينية. لا يُثبَّت أو يُنزَّل شيء دون تأكيدك (`y` في المعالج أو `--yes`).

التوثيق الكامل (كتالوج النماذج، دليل الاختيار، خارطة الطريق) موجود في [README بالصينية](README.md).
