# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""在线更新：模型列表 + 软件本身。

- 模型列表：从本项目仓库的 catalog.json 拉取最新版（新模型上线只改
  那个文件，用户不用重装软件），校验后缓存到本机；离线/失败时用
  缓存或内置列表，绝不让窗口打不开。
- 软件更新：查 GitHub Releases 最新版，比对版本号；有新版时一键
  下载对应系统的安装包到「下载」文件夹并打开（不静默替换正在运行
  的程序，避免损坏）。
"""
import json
import os
import platform
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from . import __version__
from .catalog import CATALOG, CATALOG_URL, CATALOG_VERSION, parse_catalog

REPO = "3141156041-create/local-llm-helper"
RELEASES_API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
_UA = {"User-Agent": "local-llm-helper",
       "Accept": "application/vnd.github+json"}


def _cache_dir():
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home())
        path = Path(base) / "local-llm-helper"
    elif platform.system() == "Darwin":
        path = Path.home() / "Library" / "Caches" / "local-llm-helper"
    else:
        path = Path.home() / ".cache" / "local-llm-helper"
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return path


def _fetch_json(url, timeout=12):
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ------------------------------------------------------------ model list
_catalog_cache = None  # (version, [Model], source)


def current_catalog():
    """(version, models, source) — cached online list if present,
    else the bundled one. Never touches the network."""
    global _catalog_cache
    if _catalog_cache is not None:
        return _catalog_cache
    cache_file = _cache_dir() / "catalog.json"
    try:
        version, models = parse_catalog(
            json.loads(cache_file.read_text(encoding="utf-8")))
        if version >= CATALOG_VERSION:
            _catalog_cache = (version, models, "cache")
            return _catalog_cache
    except Exception:
        pass
    _catalog_cache = (CATALOG_VERSION, list(CATALOG), "bundled")
    return _catalog_cache


def update_catalog(timeout=12):
    """Fetch the latest model list online. Returns a status dict;
    on any failure the current list stays in use."""
    global _catalog_cache
    old_version, old_models, _ = current_catalog()
    try:
        data = _fetch_json(CATALOG_URL, timeout=timeout)
        version, models = parse_catalog(data)
    except Exception as exc:
        return {"ok": False, "version": old_version,
                "count": len(old_models), "error": str(exc)}
    try:
        (_cache_dir() / "catalog.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    _catalog_cache = (version, models, "online")
    return {"ok": True, "version": version, "count": len(models),
            "changed": version != old_version or len(models) != len(old_models),
            "added": sorted({m.tag for m in models}
                            - {m.tag for m in old_models})}


# ------------------------------------------------------------ software
def parse_version(text):
    nums = re.findall(r"\d+", str(text or ""))
    return tuple(int(n) for n in nums[:3]) or (0,)


def is_newer(latest, current=__version__):
    a, b = parse_version(latest), parse_version(current)
    return a + (0,) * (3 - len(a)) > b + (0,) * (3 - len(b))


def pick_asset(assets, system=None):
    """Choose the download for this OS from release assets."""
    system = system or platform.system()
    names = [(a.get("name", ""), a.get("browser_download_url", ""))
             for a in assets or []]
    if system == "Windows":
        prefs = [lambda n: n.lower().endswith(".exe")]
    elif system == "Darwin":
        prefs = [lambda n: "macos" in n.lower() or n.lower().endswith(".zip")]
    else:
        prefs = [lambda n: "linux" in n.lower()]
    for pred in prefs:
        for name, url in names:
            if url and pred(name):
                return {"name": name, "url": url}
    return None


def check_software_update(timeout=12):
    """Latest release info vs this version. Never raises."""
    result = {"current": __version__, "latest": "", "update": False,
              "url": RELEASES_PAGE, "asset": None, "error": ""}
    try:
        data = _fetch_json(RELEASES_API, timeout=timeout)
    except Exception as exc:
        result["error"] = str(exc)
        return result
    result["latest"] = str(data.get("tag_name", "")).lstrip("v")
    result["url"] = data.get("html_url") or RELEASES_PAGE
    result["asset"] = pick_asset(data.get("assets"))
    result["update"] = bool(result["latest"]) and is_newer(result["latest"])
    return result


def downloads_dir():
    path = Path.home() / "Downloads"
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        return Path.home()
    return path


def download_update(asset, progress=None, dest_dir=None):
    """Download the new version into Downloads; returns the file path.
    The user runs it to replace the old version (never overwrite the
    running program in place)."""
    name = os.path.basename(asset["name"])
    dest = Path(dest_dir or downloads_dir()) / name
    req = urllib.request.Request(asset["url"], headers=_UA)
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
    if progress:
        progress(100)
    return str(dest)


def open_path(path):
    """Open a downloaded file / folder with the OS default handler."""
    try:
        if os.name == "nt":
            os.startfile(path)  # noqa: S606 - user-confirmed download
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", path], stdin=subprocess.DEVNULL)
        else:
            subprocess.Popen(["xdg-open", path], stdin=subprocess.DEVNULL)
        return True
    except Exception:
        return False


def check_all():
    """Both updates in one call for the window's startup check."""
    catalog = update_catalog()
    software = check_software_update()
    return {"checked_at": int(time.time()), "catalog": catalog,
            "software": software}
