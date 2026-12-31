
> 🖥️ **图形窗口版**：下载 Releases 的 `local-llm-helper-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。
🌐 [简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [العربية](README.ar.md)

# local-llm-helper · 로컬 대규모 언어 모델 원클릭 배포

내 컴퓨터에서 어떤 대규모 언어 모델이 돌아가는지 모르겠다면, 이 도구가 하드웨어를 감지해 실행 가능한 모델을 추천하고 Ollama 설치와 모델 다운로드까지 한 번에 처리합니다. 의존성 없는 순수 Python, UI 10개 언어 지원.

## 빠른 시작

```bash
git clone https://github.com/3141156041-create/local-llm-helper
cd local-llm-helper
pip install -e .
local-llm-helper --lang ko                 # 마법사: 용도 → 모델 → 배포
local-llm-helper --lang ko recommend --use code
local-llm-helper --lang ko list
local-llm-helper --lang ko deploy qwen2.5:14b --yes
```

`--lang`은 서브커맨드 앞에 둡니다(코드: `zh-CN`/`en`/`ja`/`ko`/`es`/`fr`/`de`/`pt`/`ru`/`ar`). 지정하지 않으면 환경 변수 `LOCAL_LLM_HELPER_LANG`/`LANG`/`LC_ALL`에서 감지하고, 없으면 중국어가 기본값입니다. 확인 없이 설치나 다운로드를 하지 않습니다(마법사에서 `y` 또는 `--yes`).

자세한 문서(모델 목록, 선택 가이드, 로드맵)는 [중국어 README](README.md)를 참고하세요.
