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
import json
import os
import platform
import re
import shutil
import threading
import subprocess
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

from .i18n import DEFAULT_LANG, t

OLLAMA_SITE = "https://" + "ollama" + ".com"
_UA = {"User-Agent": "local-llm-helper"}


# ---------------------------------------------------------- 实时下载进度
_SIZE_UNITS = {"B": 1, "KB": 1000, "MB": 1000 ** 2, "GB": 1000 ** 3,
               "TB": 1000 ** 4, "KIB": 1024, "MIB": 1024 ** 2,
               "GIB": 1024 ** 3}


def parse_size(text):
    """'2.1 GB' / '512 KB' -> bytes (int) or None."""
    m = re.match(r"\s*([\d.]+)\s*([KMGT]?I?B)", str(text), re.I)
    if not m:
        return None
    return int(float(m.group(1)) * _SIZE_UNITS[m.group(2).upper()])


def parse_pull_line(line):
    """解析 `ollama pull` 一行进度（CLI 兜底路径）。
    例：pulling abc: 45% ▕███ ▏ 2.1 GB/4.7 GB  25 MB/s  1m30s"""
    if not line:
        return None
    out = {}
    m = re.search(r"(\d{1,3}(?:\.\d+)?)%", line)
    if m:
        out["percent"] = min(100.0, float(m.group(1)))
    m = re.search(r"([\d.]+\s*[KMGT]?I?B)\s*/\s*([\d.]+\s*[KMGT]?I?B)",
                  line, re.I)
    if m:
        out["downloaded_bytes"] = parse_size(m.group(1))
        out["total_bytes"] = parse_size(m.group(2))
    m = re.search(r"([\d.]+\s*[KMGT]?I?B)/s", line, re.I)
    if m:
        out["speed_bps"] = parse_size(m.group(1))
    if not out:
        return None
    if out.get("total_bytes") and out.get("downloaded_bytes") is not None:
        out["remaining_bytes"] = max(
            0, out["total_bytes"] - out["downloaded_bytes"])
        if out.get("speed_bps"):
            out["eta_seconds"] = out["remaining_bytes"] / out["speed_bps"]
    return out


class PullProgress:
    """汇总 Ollama /api/pull 各 layer 的 completed/total，算速度与剩余。

    旧版只从 CLI 输出抠整数百分比、且管道缓冲读不到实时数据，
    界面长时间卡在 2%/5%。这里按字节汇总：已下载、总大小、还剩
    多少、实时速度（EMA 平滑）、预计剩余秒数。"""

    def __init__(self):
        self.layers = {}          # digest -> (completed, total)
        self.started = time.time()
        self._last_t = self.started
        self._last_bytes = 0
        self.speed_bps = 0.0

    def update(self, digest, total, completed):
        if digest and total:
            prev = self.layers.get(digest, (0, total))[0]
            self.layers[digest] = (max(prev, completed or 0), total)
        return self.snapshot()

    def snapshot(self, status=""):
        downloaded = sum(c for c, _ in self.layers.values())
        total = sum(t for _, t in self.layers.values())
        now = time.time()
        dt = now - self._last_t
        if not self.speed_bps and downloaded > self._last_bytes and \
                self._last_bytes == 0 and downloaded > 50_000_000:
            # 断点续传首帧已有大量字节，不算作瞬时速度
            self._last_t, self._last_bytes = now, downloaded
        elif dt >= 0.25 and downloaded >= self._last_bytes:
            inst = (downloaded - self._last_bytes) / dt
            self.speed_bps = (inst if not self.speed_bps
                              else self.speed_bps * 0.65 + inst * 0.35)
            self._last_t, self._last_bytes = now, downloaded
        remaining = max(0, total - downloaded) if total else 0
        return {
            "percent": round(downloaded * 100.0 / total, 1) if total else 0.0,
            "downloaded_bytes": downloaded,
            "total_bytes": total,
            "remaining_bytes": remaining,
            "speed_bps": int(self.speed_bps),
            "eta_seconds": (round(remaining / self.speed_bps)
                            if self.speed_bps > 0 and remaining else None),
            "elapsed_seconds": round(now - self.started, 1),
            "stage": status or "pulling",
        }


def pull_via_api(tag, api_base, on_progress, register_resp=None):
    """POST /api/pull 流式拉取，逐行 NDJSON 实时回调字节级进度。
    返回 (ok, message, saw_progress)。取消时外部关闭 register 的 resp。"""
    body = json.dumps({"model": tag, "stream": True}).encode("utf-8")
    req = urllib.request.Request(
        api_base + "/api/pull", data=body,
        headers={"Content-Type": "application/json", **_UA})
    tracker = PullProgress()
    saw = False
    try:
        resp = urllib.request.urlopen(req, timeout=60)
    except Exception as exc:
        return False, str(exc), False
    if register_resp is not None:
        register_resp(resp)
    try:
        while True:
            line = resp.readline()
            if not line:
                break
            try:
                data = json.loads(line.decode("utf-8", errors="replace"))
            except Exception:
                continue
            if data.get("error"):
                return False, str(data["error"]), saw
            status = str(data.get("status") or "")
            if data.get("total"):
                saw = True
                snap = tracker.update(data.get("digest") or status,
                                      int(data["total"]),
                                      int(data.get("completed") or 0))
                on_progress(snap)
            elif status:
                snap = tracker.snapshot(status)
                on_progress(snap)
            if status == "success":
                snap = tracker.snapshot("success")
                snap["percent"] = 100.0
                snap["remaining_bytes"] = 0
                on_progress(snap)
                return True, "", True
        return False, "pull stream ended early", saw
    except Exception as exc:
        return False, str(exc), saw
    finally:
        try:
            resp.close()
        except Exception:
            pass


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


def _run_install(cmd, timeout=900, progress=None):
    """流式跑安装命令：解析输出百分比；无输出时每 2 秒心跳回调
    已等待秒数，界面不会长时间卡在固定百分比看起来像死机。"""
    started = time.time()
    stop = threading.Event()

    def heartbeat():
        while not stop.wait(2):
            if progress:
                progress({"percent": None, "stage": "install",
                          "elapsed_seconds": round(time.time() - started, 1)})

    if progress:
        threading.Thread(target=heartbeat, daemon=True).start()
    try:
        proc = subprocess.Popen(
            cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, **_no_window_kwargs())
        chunks, buf = [], b""
        deadline = started + timeout
        while True:
            if time.time() > deadline:
                proc.kill()
                return 1, "install timed out"
            try:
                chunk = os.read(proc.stdout.fileno(), 4096)
            except Exception:
                chunk = proc.stdout.read(4096)
            if not chunk:
                break
            chunks.append(chunk)
            buf = (buf + chunk)[-2000:]
            if progress:
                pcts = re.findall(rb"(\d{1,3})%", buf)
                if pcts:
                    progress({"percent": min(100.0, float(pcts[-1])),
                              "stage": "install",
                              "elapsed_seconds": round(
                                  time.time() - started, 1)})
        proc.wait()
        out = b"".join(chunks).decode("utf-8", errors="replace")
        return proc.returncode, out.strip()
    except Exception as exc:
        return 1, str(exc)
    finally:
        stop.set()


def _download(url, dest, progress=None):
    """下载并实时回调字节级进度：已下载/总大小/还剩/速度/预计剩余。"""
    req = urllib.request.Request(url, headers=_UA)
    tracker = PullProgress()
    with urllib.request.urlopen(req, timeout=60) as resp, \
            open(dest, "wb") as f:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        last_report = 0.0
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            now = time.time()
            if progress and (now - last_report >= 0.25 or done == total):
                last_report = now
                if total:
                    progress(tracker.update("file", total, done))
                else:
                    progress({"percent": None, "stage": "download",
                              "downloaded_bytes": done, "total_bytes": 0,
                              "remaining_bytes": 0, "speed_bps": 0,
                              "eta_seconds": None,
                              "elapsed_seconds": round(
                                  now - tracker.started, 1)})


def _install_windows_direct(progress=None):
    """Official installer, silent (Inno Setup switches)."""
    with tempfile.TemporaryDirectory() as tmp:
        setup = os.path.join(tmp, "OllamaSetup.exe")
        _download(f"{OLLAMA_SITE}/download/OllamaSetup.exe", setup, progress)
        return _run_install([setup, "/VERYSILENT", "/SUPPRESSMSGBOXES",
                             "/NORESTART"], progress=progress)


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
        code, out = _run_install(cmd, progress=progress)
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
