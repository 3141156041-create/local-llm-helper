
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · ローカル大規模言語モデルをワンクリック導入

自分のPCでどの大規模言語モデルが動くか分からない？このツールはハードウェアを検出し、動くモデルを推薦し、Ollama の導入とモデルのダウンロードまで一括で行います。依存なしの純 Python、UI は10言語対応。

## クイックスタート

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang ja                 # ウィザード：用途→モデル→導入
local-llm-helper --lang ja recommend --use code
local-llm-helper --lang ja list
local-llm-helper --lang ja deploy qwen2.5:14b --yes
```

`--lang` はサブコマンドの前に置きます（コード：`zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`）。指定がなければ環境変数 `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL` から判定し、なければ中国語が既定です。確認なしにインストールやダウンロードは行いません（ウィザードで `y`、または `--yes`）。

詳しいドキュメント（モデル一覧、選び方、ロードマップ）は[中国語版 README](README.md)をご覧ください。
