"""一键安装 Ollama + 拉取模型 + 启动聊天。所有执行动作需 --yes 确认。"""
import platform
import shutil
import subprocess

from .i18n import DEFAULT_LANG, t

OLLAMA_SITE = "https://" + "ollama" + ".com"


def ollama_installed() -> bool:
    return shutil.which("ollama") is not None


def install_command(lang: str = DEFAULT_LANG):
    system = platform.system()
    if system == "Windows":
        return (t("install_winget", lang), ["winget", "install", "--id", "Ollama.Ollama", "-e"])
    if system == "Darwin":
        if shutil.which("brew"):
            return (t("install_brew", lang), ["brew", "install", "ollama"])
        return (t("install_mac_download", lang, url=f"{OLLAMA_SITE}/download"), None)
    return (t("install_script", lang),
            ["sh", "-c", f"curl -fsSL {OLLAMA_SITE}/install.sh | sh"])


def installed_models():
    if not ollama_installed():
        return []
    out = subprocess.run(["ollama", "list"], capture_output=True, text=True)
    lines = out.stdout.strip().splitlines()[1:]
    return [line.split()[0] for line in lines if line.strip()]


def pull(tag: str, lang: str = DEFAULT_LANG) -> int:
    print(t("pull_downloading", lang, tag=tag))
    return subprocess.call(["ollama", "pull", tag])


def chat(tag: str, lang: str = DEFAULT_LANG) -> int:
    print(t("chat_enter", lang, tag=tag))
    return subprocess.call(["ollama", "run", tag])


def webui_command(lang: str = DEFAULT_LANG) -> str:
    return ("docker run -d -p 3000:8080 "
            "--add-host=host.docker.internal:host-gateway "
            "-v open-webui:/app/backend/data --name open-webui "
            "--restart always ghcr.io/open-webui/open-webui:main"
            "  # " + t("webui_comment", lang, url="http://localhost:3000"))
