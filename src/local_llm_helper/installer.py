# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""一键安装 Ollama + 拉取模型。所有执行动作需用户确认后调用。

修「一键部署不能用」：
- 不再只靠 PATH 找 ollama：Windows 装到 %LOCALAPPDATA%\\Programs\\Ollama
  后，正在运行的 exe 的 PATH 不会刷新，旧版装完仍报「未安装」。
  现在按已知安装路径逐个找。
- winget 加 --silent 与协议接受参数：旧版会卡在交互确认上，
  窗口版 exe 无控制台，看起来就是点了没反应/永远部署中。
- 所有子进程 stdin=DEVNULL + CREATE_NO_WINDOW + 超时，不闪黑框不挂死。
- winget 不可用时自动下载官方安装包静默安装；macOS 无 brew 时
  下载官方压缩包解到 ~/Applications，不再只给一句「去官网下载」。
"""
import os
import platform
import shutil
import subprocess
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

from .i18n import DEFAULT_LANG, t

OLLAMA_SITE = "https://" + "ollama" + ".com"
_UA = {"User-Agent": "local-llm-helper"}


def _no_window_kwargs():
    if os.name == "nt":
        return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
    return {}


def ollama_candidates():
    """Known install locations, most specific first."""
    system = platform.system()
    paths = []
    env = os.environ.get("OLLAMA_EXE")
    if env:
        paths.append(env)
    if system == "Windows":
        for root in (os.environ.get("LOCALAPPDATA", ""),
                     os.environ.get("ProgramFiles", ""),
                     os.environ.get("ProgramFiles(x86)", "")):
            if root:
                paths.append(os.path.join(root, "Programs", "Ollama",
                                          "ollama.exe"))
                paths.append(os.path.join(root, "Ollama", "ollama.exe"))
    elif system == "Darwin":
        paths += ["/opt/homebrew/bin/ollama", "/usr/local/bin/ollama",
                  str(Path.home() / "Applications" / "Ollama.app"
                      / "Contents" / "Resources" / "ollama"),
                  "/Applications/Ollama.app/Contents/Resources/ollama"]
    else:
        paths += ["/usr/local/bin/ollama", "/usr/bin/ollama",
                  str(Path.home() / ".local" / "bin" / "ollama")]
    return paths


def find_ollama():
    """Full path to the ollama executable, or None. PATH first, then the
    known install dirs (PATH of a running exe does not refresh)."""
    found = shutil.which("ollama")
    if found:
        return found
    for path in ollama_candidates():
        if path and os.path.isfile(path):
            return path
    return None


def ollama_installed() -> bool:
    return find_ollama() is not None


def install_command(lang: str = DEFAULT_LANG):
    system = platform.system()
    if system == "Windows":
        if shutil.which("winget"):
            return (t("install_winget", lang),
                    ["winget", "install", "--id", "Ollama.Ollama", "-e",
                     "--silent", "--accept-package-agreements",
                     "--accept-source-agreements"])
        return (t("install_winget", lang), None)  # direct download fallback
    if system == "Darwin":
        if shutil.which("brew"):
            return (t("install_brew", lang), ["brew", "install", "ollama"])
        return (t("install_mac_download", lang, url=f"{OLLAMA_SITE}/download"),
                None)  # direct download fallback
    return (t("install_script", lang),
            ["sh", "-c", f"curl -fsSL {OLLAMA_SITE}/install.sh | sh"])


def _run_install(cmd, timeout=900):
    try:
        proc = subprocess.run(cmd, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout,
                              **_no_window_kwargs())
        out = (proc.stdout + proc.stderr).decode("utf-8", errors="replace")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 1, "install timed out"
    except Exception as exc:
        return 1, str(exc)


def _download(url, dest, progress=None):
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=60) as resp, \
            open(dest, "wb") as f:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if progress and total:
                progress(min(99, int(done * 100 / total)))


def _install_windows_direct(progress=None):
    """Official installer, silent (Inno Setup switches)."""
    with tempfile.TemporaryDirectory() as tmp:
        setup = os.path.join(tmp, "OllamaSetup.exe")
        _download(f"{OLLAMA_SITE}/download/OllamaSetup.exe", setup, progress)
        return _run_install([setup, "/VERYSILENT", "/SUPPRESSMSGBOXES",
                             "/NORESTART"])


def _install_macos_direct(progress=None):
    """Official app zip into ~/Applications (no admin needed)."""
    apps = Path.home() / "Applications"
    apps.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = os.path.join(tmp, "Ollama-darwin.zip")
        _download(f"{OLLAMA_SITE}/download/Ollama-darwin.zip", archive,
                  progress)
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(apps)
    exe = apps / "Ollama.app" / "Contents" / "Resources" / "ollama"
    if exe.is_file():
        exe.chmod(0o755)
        return 0, ""
    return 1, "Ollama.app not found after extract"


def install_ollama(lang: str = DEFAULT_LANG, progress=None):
    """One-click install. Returns (ok, message). Tries the package
    manager first, then the official direct download; verifies by
    actually locating the executable afterwards."""
    if ollama_installed():
        return True, ""
    desc, cmd = install_command(lang)
    errors = []
    if cmd is not None:
        code, out = _run_install(cmd)
        if code == 0 and _wait_found():
            return True, ""
        errors.append(out[-300:] or desc)
    system = platform.system()
    try:
        if system == "Windows":
            code, out = _install_windows_direct(progress)
        elif system == "Darwin":
            code, out = _install_macos_direct(progress)
        else:
            code, out = 1, ""
        if code == 0 and _wait_found():
            return True, ""
        if out:
            errors.append(out[-300:])
    except Exception as exc:
        errors.append(str(exc))
    return False, (errors[-1] if errors else desc)


def _wait_found(seconds=20):
    deadline = time.time() + seconds
    while time.time() < deadline:
        if ollama_installed():
            return True
        time.sleep(1)
    return ollama_installed()


def installed_models():
    exe = find_ollama()
    if not exe:
        return []
    try:
        out = subprocess.run([exe, "list"], stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=20,
                             **_no_window_kwargs())
    except Exception:
        return []
    text = out.stdout.decode("utf-8", errors="replace")
    lines = text.strip().splitlines()[1:]
    return [line.split()[0] for line in lines if line.strip()]


def pull(tag: str, lang: str = DEFAULT_LANG) -> int:
    print(t("pull_downloading", lang, tag=tag))
    exe = find_ollama() or "ollama"
    return subprocess.call([exe, "pull", tag])


def chat(tag: str, lang: str = DEFAULT_LANG) -> int:
    print(t("chat_enter", lang, tag=tag))
    exe = find_ollama() or "ollama"
    return subprocess.call([exe, "run", tag])


def webui_command(lang: str = DEFAULT_LANG) -> str:
    return ("docker run -d -p 3000:8080 "
            "--add-host=host.docker.internal:host-gateway "
            "-v open-webui:/app/backend/data --name open-webui "
            "--restart always ghcr.io/open-webui/open-webui:main"
            "  # " + t("webui_comment", lang, url="http://localhost:3000"))
