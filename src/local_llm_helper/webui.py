# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""Clean minimal desktop window: one-click Ollama model deployment.

Zero dependencies. Serves the single-file page on 127.0.0.1 and opens it
like a native app (pywebview if installed, else Edge/Chrome ``--app``
window, else default browser). Deploy/chat run through the local Ollama
install; nothing leaves this computer except the model download itself.
The page pings the local server; when the window closes the pings stop
and this process exits, so a windowed exe never lingers invisibly.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__, installer, updates
from .app_html import HTML, UI
from .hardware import detect
from .i18n import DEFAULT_LANG, detect_lang, model_note, normalize_lang
from .recommend import recommend, tier

CATALOG = updates.current_catalog()[1]

TITLE = "本地大模型助手"
OLLAMA_API = "http://127.0.0.1:11434"
_TAG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-/]*(:[A-Za-z0-9._\-]+)?$")
_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
    '<rect width="1024" height="1024" rx="228" fill="#8b5cf6"/>'
    '<g stroke="#fff" stroke-width="62" stroke-linecap="round" '
    'stroke-linejoin="round"><rect x="342" y="342" width="340" height="340" '
    'rx="64" fill="none"/><rect x="452" y="452" width="120" height="120" '
    'rx="36" fill="#fff" stroke="none"/>'
    '<path d="M412 342 V252 M512 342 V252 M612 342 V252 M412 682 V772 '
    'M512 682 V772 M612 682 V772 M342 412 H252 M342 512 H252 M342 612 H252 '
    'M682 412 H772 M682 512 H772 M682 612 H772" stroke-width="48"/></g></svg>'
)

_hw_cache = None
_jobs = {}
_jobs_lock = threading.Lock()


def render_html(lang=DEFAULT_LANG):
    ui = json.dumps(UI, ensure_ascii=False).replace("</", "<\\/")
    return (HTML.replace("__UI_JSON__", ui)
                .replace("__ICON_SVG__", _ICON_SVG)
                .replace("__ICON_URI__",
                         urllib.parse.quote(_ICON_SVG, safe=""))
                .replace("__DEFAULT_LANG__", normalize_lang(lang)))


def hardware(refresh=False):
    global _hw_cache
    if _hw_cache is None or refresh:
        _hw_cache = detect()
    return _hw_cache


def ollama_running(timeout=1.5):
    try:
        with urllib.request.urlopen(OLLAMA_API + "/api/version",
                                    timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def ensure_serve(wait=20):
    """Start `ollama serve` in the background if the API is down."""
    if ollama_running():
        return True
    exe = installer.find_ollama()
    if not exe:
        return False
    try:
        kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
        if sys.platform.startswith("win"):
            kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen([exe, "serve"], **kwargs)
    except Exception:
        return False
    deadline = time.time() + wait
    while time.time() < deadline:
        if ollama_running():
            return True
        time.sleep(0.4)
    return False


def installed_tags():
    tags = []
    if ollama_running():
        try:
            with urllib.request.urlopen(OLLAMA_API + "/api/tags",
                                        timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            tags = [m["name"] for m in data.get("models", [])]
        except Exception:
            tags = []
    if not tags and installer.ollama_installed():
        try:
            tags = installer.installed_models()
        except Exception:
            tags = []
    return tags


def state_payload(lang=DEFAULT_LANG, refresh=False):
    lang = normalize_lang(lang)
    hw = hardware(refresh=refresh)
    installed = installed_tags()
    catalog_version, catalog, catalog_source = updates.current_catalog()
    rec_tags = {m.tag for use in ("chinese", "code", "reasoning",
                                   "general", "vision", "video")
                for m, _ in recommend(hw, use, limit=3, catalog=catalog)}
    best_use = "chinese" if lang in ("zh-CN", "ja", "ko") else "general"
    best = recommend(hw, best_use, limit=1, catalog=catalog)
    best_tag = best[0][0].tag if best else ""
    models = [{
        "name": m.name, "tag": m.tag, "platform": m.platform,
        "params_b": m.params_b, "size_gb": m.size_gb,
        "strengths": list(m.strengths),
        "engine": getattr(m, "engine", "ollama"),
        "note": model_note(m.tag, lang, m.note),
        "tier": tier(m, hw),
        "installed": m.tag in installed,
        "recommended": m.tag in rec_tags,
    } for m in catalog]
    gpu = UI[lang].get("hardware") and hw.gpu  # keep raw GPU name
    return {
        "lang": lang,
        "hardware": {"os": hw.os_name, "cpu": hw.cpu, "cores": hw.cpu_cores,
                     "ram_gb": hw.ram_gb, "gpu": gpu, "vram_gb": hw.vram_gb,
                     "disk_free_gb": hw.disk_free_gb, "model": hw.model,
                     "detected": hw.detected},
        "version": __version__, "best_tag": best_tag,
        "catalog": {"version": catalog_version, "source": catalog_source,
                    "count": len(catalog)},
        "ollama": installer.ollama_installed(),
        "ollama_running": ollama_running(),
        "installed": installed,
        "models": models,
    }


def valid_tag(tag):
    return isinstance(tag, str) and bool(_TAG_RE.match(tag)) and ".." not in tag


def _set_job(job, **kw):
    with _jobs_lock:
        job.update(kw)


def _job_progress(job, snap, message):
    """把字节级进度快照写进 job（前端 0.5 秒轮询实时显示）。"""
    kw = {"message": message, "updated_at": time.time()}
    if isinstance(snap, dict):
        if snap.get("percent") is not None:
            kw["progress"] = round(float(snap["percent"]), 1)
        for key in ("downloaded_bytes", "total_bytes", "remaining_bytes",
                    "speed_bps", "eta_seconds", "elapsed_seconds", "stage"):
            if snap.get(key) is not None:
                kw[key] = snap[key]
    elif isinstance(snap, (int, float)):
        kw["progress"] = round(float(snap), 1)
    _set_job(job, **kw)


def _deploy_worker(job, tag, lang):
    u = UI[normalize_lang(lang)]
    try:
        _, catalog, _ = updates.current_catalog()
        model = next((m for m in catalog if m.tag == tag), None)
        if model is not None and getattr(model, "engine", "ollama") != "ollama":
            _set_job(job, status="error", message=u["comfyui_note"])
            return
        hw = hardware()
        if model and hw.disk_free_gb and \
                hw.disk_free_gb < model.size_gb * 1.15:
            _set_job(job, status="error",
                     message=u["disk_low"].replace("{need}", str(model.size_gb))
                     .replace("{free}", str(hw.disk_free_gb)))
            return
        _set_job(job, started_at=time.time(), stage="preparing")
        if not installer.ollama_installed():
            _set_job(job, message=u["installing"], progress=0, stage="install")
            ok, message = installer.install_ollama(
                lang, progress=lambda snap: _job_progress(
                    job, snap, u["installing"]))
            if not ok:
                _set_job(job, status="error", message=message or u["failed"])
                return
        if tag in installed_tags():
            ensure_serve()
            _set_job(job, status="done", progress=100, message=u["done"],
                     remaining_bytes=0, eta_seconds=0)
            return
        if not ensure_serve():
            _set_job(job, status="error", message=u["serve_failed"])
            return
        _set_job(job, message=u["pulling"], progress=0, stage="pulling",
                 downloaded_bytes=0,
                 total_bytes=int(model.size_gb * 1_000_000_000) if model else 0)
        # 主路径：Ollama /api/pull 流式接口，字节级实时进度
        # （已下载/还剩多少/速度/预计剩余），不再卡在固定百分比。
        ok, message, saw = installer.pull_via_api(
            tag, OLLAMA_API,
            on_progress=lambda snap: _job_progress(job, snap, u["pulling"]),
            register_resp=lambda resp: _set_job(job, _resp=resp))
        if job.get("status") == "cancelled":
            return
        if ok:
            ensure_serve()
            _set_job(job, status="done", progress=100, message=u["done"],
                     remaining_bytes=0, eta_seconds=0)
            return
        if saw:
            _set_job(job, status="error", message=message or u["failed"])
            return
        # 兜底：API 不可用时走 CLI，无缓冲读 + 解析字节/速度
        exe = installer.find_ollama() or "ollama"
        kwargs = {"stdout": subprocess.PIPE, "stderr": subprocess.STDOUT,
                  "stdin": subprocess.DEVNULL}
        if os.name == "nt":
            kwargs["creationflags"] = getattr(
                subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.Popen([exe, "pull", tag], **kwargs)
        _set_job(job, _proc=proc)
        tail, buf = "", b""
        while True:
            try:
                chunk = os.read(proc.stdout.fileno(), 4096)
            except Exception:
                chunk = proc.stdout.read(4096)
            if not chunk:
                break
            buf += chunk
            parts = re.split(rb"[\r\n]+", buf)
            buf = parts.pop() if parts else b""
            for part in parts:
                text = part.decode("utf-8", errors="replace")
                tail = (tail + text)[-800:]
                snap = installer.parse_pull_line(text)
                if snap:
                    _job_progress(job, snap, u["pulling"])
        proc.wait()
        if job.get("status") == "cancelled":
            return
        if proc.returncode == 0:
            ensure_serve()
            _set_job(job, status="done", progress=100, message=u["done"],
                     remaining_bytes=0, eta_seconds=0)
        else:
            _set_job(job, status="error",
                     message=tail.strip()[-300:] or u["failed"])
    except Exception as exc:  # never crash the window
        if job.get("status") != "cancelled":
            _set_job(job, status="error", message=str(exc))

def start_deploy(tag, lang=DEFAULT_LANG):
    if not valid_tag(tag):
        raise ValueError("bad model tag")
    with _jobs_lock:
        for job in _jobs.values():
            if job["status"] == "running":
                if job["tag"] == tag:
                    return job
                raise RuntimeError("busy")
        job = {"id": uuid.uuid4().hex, "tag": tag, "status": "running",
               "progress": 0, "message": "", "downloaded_bytes": 0,
               "total_bytes": 0, "remaining_bytes": 0, "speed_bps": 0,
               "eta_seconds": None, "elapsed_seconds": 0, "stage": "",
               "started_at": time.time(), "updated_at": time.time()}
        _jobs[job["id"]] = job
    threading.Thread(target=_deploy_worker, args=(job, tag, lang),
                     daemon=True).start()
    return job


def cancel_deploy(job_id):
    job = _jobs.get(job_id)
    if not job or job["status"] != "running":
        return False
    _set_job(job, status="cancelled", message="")
    resp = job.get("_resp")
    if resp is not None:
        try:
            resp.close()
        except Exception:
            pass
    proc = job.get("_proc")
    if proc is not None:
        try:
            proc.terminate()
        except Exception:
            pass
    return True


def public_job(job):
    return {k: v for k, v in job.items() if not k.startswith("_")}


def chat(tag, message):
    if not valid_tag(tag):
        raise ValueError("bad model tag")
    message = (message or "").strip()[:4000]
    if not message:
        raise ValueError("empty message")
    if not ensure_serve():
        raise RuntimeError("Ollama is not running")
    body = json.dumps({"model": tag, "stream": False, "messages": [
        {"role": "user", "content": message}]}).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_API + "/api/chat", data=body,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return (data.get("message") or {}).get("content", "")


def remove_model(tag):
    if not valid_tag(tag):
        raise ValueError("bad model tag")
    exe = installer.find_ollama()
    if not exe:
        raise RuntimeError("Ollama is not installed")
    proc = subprocess.run([exe, "rm", tag], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout)[-300:])
    return True


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    last_ping = 0.0


def make_server(port=0, lang=DEFAULT_LANG):
    html = render_html(lang).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, body, ctype="application/json", status=200):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            self.server.last_ping = time.time()
            if parsed.path == "/__ping":
                return self._send(b"ok", "text/plain")
            if parsed.path in ("/", "/index.html"):
                return self._send(html, "text/html; charset=utf-8")
            if parsed.path == "/api/state":
                lang_q = (qs.get("lang") or [DEFAULT_LANG])[0]
                refresh = (qs.get("refresh") or ["0"])[0] == "1"
                return self._send(state_payload(lang_q, refresh=refresh))
            if parsed.path == "/api/job":
                job = _jobs.get((qs.get("id") or [""])[0])
                if job is None:
                    return self._send({"error": "no such job"}, status=404)
                return self._send(public_job(job))
            return self._send({"error": "not found"}, status=404)

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            self.server.last_ping = time.time()
            try:
                length = int(self.headers.get("Content-Length") or 0)
                data = json.loads(self.rfile.read(length) or b"{}")
            except Exception:
                return self._send({"error": "bad json"}, status=400)
            try:
                if parsed.path == "/api/deploy":
                    job = start_deploy(data.get("tag"),
                                       data.get("lang", DEFAULT_LANG))
                    return self._send(public_job(job))
                if parsed.path == "/api/cancel":
                    return self._send({"ok": cancel_deploy(data.get("id"))})
                if parsed.path == "/api/update-catalog":
                    result = updates.update_catalog()
                    return self._send(result)
                if parsed.path == "/api/check-update":
                    return self._send(updates.check_software_update())
                if parsed.path == "/api/download-update":
                    info = updates.check_software_update()
                    if not info["asset"]:
                        return self._send({"error": "no asset"}, status=400)
                    path = updates.download_update(info["asset"])
                    updates.open_path(os.path.dirname(path))
                    return self._send({"ok": True, "path": path,
                                       "latest": info["latest"]})
                if parsed.path == "/api/chat":
                    return self._send({"reply": chat(data.get("tag"),
                                                     data.get("message"))})
                if parsed.path == "/api/remove":
                    remove_model(data.get("tag"))
                    return self._send({"ok": True})
            except (ValueError, RuntimeError) as exc:
                return self._send({"error": str(exc)}, status=400)
            except Exception as exc:
                return self._send({"error": str(exc)}, status=500)
            return self._send({"error": "not found"}, status=404)

        def log_message(self, *args):
            pass

    srv = _Server(("127.0.0.1", port), Handler)
    srv.last_ping = time.time()
    return srv


def _browser_candidates():
    names = []
    if sys.platform.startswith("win"):
        roots = [os.environ.get("ProgramFiles(x86)", ""),
                 os.environ.get("ProgramFiles", ""),
                 os.environ.get("LOCALAPPDATA", "")]
        for root in roots:
            if root:
                names += [os.path.join(root, r"Microsoft\Edge\Application\msedge.exe"),
                          os.path.join(root, r"Google\Chrome\Application\chrome.exe")]
        names += ["msedge", "chrome"]
    elif sys.platform == "darwin":
        names += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "microsoft-edge", "google-chrome"]
    else:
        names += ["microsoft-edge", "google-chrome", "google-chrome-stable",
                  "chromium", "chromium-browser", "brave-browser"]
    found = []
    for n in names:
        try:
            path = n if os.path.isfile(n) else shutil.which(n)
        except Exception:
            path = None
        if path and path not in found:
            found.append(path)
    return found


def _open_app_window(url):
    for exe in _browser_candidates():
        profile = Path.home() / ".cache" / "local-llm-helper" / "browser-profile"
        try:
            profile.mkdir(parents=True, exist_ok=True)
            return subprocess.Popen(
                [exe, f"--app={url}", "--window-size=1180,800",
                 f"--user-data-dir={profile}", "--no-first-run",
                 "--disable-extensions"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            continue
    return None


def main(argv=None):
    lang = detect_lang()
    srv = make_server(lang=lang)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        try:
            import webview  # optional: true native window when available
            webview.create_window(TITLE, url, width=1180, height=800,
                                  min_size=(860, 560))
            webview.start()
            return 0
        except ImportError:
            pass
        started = time.time()
        srv.last_ping = started
        proc = _open_app_window(url)
        if proc is None:
            webbrowser.open(url)
        # 不以浏览器子进程退出判关窗：profile 已被占用/二次启动时
        # Edge/Chrome 新进程会立刻交接退出，旧逻辑会随即关服务，
        # 窗口打开即失效。只看页面 ping；首次 ping 前给足冷启动时间。
        seen_ping = False
        while True:
            time.sleep(1)
            if srv.last_ping > started:
                seen_ping = True
            if seen_ping and time.time() - srv.last_ping > 25:
                break
            if not seen_ping and time.time() - started > 180:
                break
        return 0
    finally:
        srv.shutdown()
        srv.server_close()


def self_test():
    """Headless smoke test: page renders, state API answers; no GUI."""
    html = render_html()
    for token in ("nav_discover", "confirmDeploy", "/api/deploy", "/api/chat",
                  "/api/update-catalog", "/api/check-update", "redetect",
                  "prefers-color-scheme", "tier-fast"):
        assert token in html, token
    srv = make_server()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        with urllib.request.urlopen(base + "/", timeout=10) as resp:
            assert resp.status == 200
            assert "Local LLM" in resp.read().decode("utf-8")
        with urllib.request.urlopen(base + "/api/state?lang=en",
                                    timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        assert len(data["models"]) >= 80 and "hardware" in data
    finally:
        srv.shutdown()
        srv.server_close()
    print("self-test ok: deploy window page + state served")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    raise SystemExit(main())
