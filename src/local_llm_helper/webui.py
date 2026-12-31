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

from . import installer
from .app_html import HTML, UI
from .catalog import CATALOG
from .hardware import detect
from .i18n import DEFAULT_LANG, detect_lang, model_note, normalize_lang
from .recommend import recommend, tier

TITLE = "Local LLM"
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


def hardware():
    global _hw_cache
    if _hw_cache is None:
        _hw_cache = detect()
    return _hw_cache


def ollama_running(timeout=1.5):
    try:
        with urllib.request.urlopen(OLLAMA_API + "/api/version",
                                    timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def ensure_serve(wait=6):
    """Start `ollama serve` in the background if the API is down."""
    if ollama_running():
        return True
    exe = shutil.which("ollama")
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


def state_payload(lang=DEFAULT_LANG):
    lang = normalize_lang(lang)
    hw = hardware()
    installed = installed_tags()
    rec_tags = {m.tag for use in ("chinese", "code", "reasoning",
                                   "general", "vision")
                for m, _ in recommend(hw, use, limit=3)}
    models = [{
        "name": m.name, "tag": m.tag, "platform": m.platform,
        "params_b": m.params_b, "size_gb": m.size_gb,
        "strengths": list(m.strengths),
        "note": model_note(m.tag, lang, m.note),
        "tier": tier(m, hw),
        "installed": m.tag in installed,
        "recommended": m.tag in rec_tags,
    } for m in CATALOG]
    gpu = UI[lang].get("hardware") and hw.gpu  # keep raw GPU name
    return {
        "lang": lang,
        "hardware": {"os": hw.os_name, "cpu": hw.cpu, "cores": hw.cpu_cores,
                     "ram_gb": hw.ram_gb, "gpu": gpu, "vram_gb": hw.vram_gb},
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


def _deploy_worker(job, tag, lang):
    u = UI[normalize_lang(lang)]
    try:
        if not installer.ollama_installed():
            _set_job(job, message=u["installing"], progress=2)
            desc, cmd = installer.install_command(lang)
            if cmd is None:
                _set_job(job, status="error", message=desc)
                return
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0 or not installer.ollama_installed():
                _set_job(job, status="error",
                         message=(proc.stderr or desc)[-300:])
                return
        if tag in installed_tags():
            _set_job(job, status="done", progress=100, message=u["done"])
            return
        _set_job(job, message=u["pulling"], progress=5)
        exe = shutil.which("ollama") or "ollama"
        proc = subprocess.Popen([exe, "pull", tag],
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        tail = ""
        for line in proc.stdout:
            tail = (tail + line)[-500:]
            m = re.search(r"(\d{1,3})%", line)
            if m:
                _set_job(job, progress=max(5, min(99, int(m.group(1)))),
                         message=u["pulling"])
        proc.wait()
        if proc.returncode == 0:
            ensure_serve()
            _set_job(job, status="done", progress=100, message=u["done"])
        else:
            _set_job(job, status="error", message=tail.strip()[-300:]
                     or u["failed"])
    except Exception as exc:  # never crash the window
        _set_job(job, status="error", message=str(exc))


def start_deploy(tag, lang=DEFAULT_LANG):
    if not valid_tag(tag):
        raise ValueError("bad model tag")
    with _jobs_lock:
        for job in _jobs.values():
            if job["status"] == "running":
                return job
        job = {"id": uuid.uuid4().hex, "tag": tag, "status": "running",
               "progress": 0, "message": ""}
        _jobs[job["id"]] = job
    threading.Thread(target=_deploy_worker, args=(job, tag, lang),
                     daemon=True).start()
    return job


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
    exe = shutil.which("ollama")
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
                return self._send(state_payload(lang_q))
            if parsed.path == "/api/job":
                job = _jobs.get((qs.get("id") or [""])[0])
                if job is None:
                    return self._send({"error": "no such job"}, status=404)
                return self._send(job)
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
                    return self._send(job)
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
        path = n if os.path.isfile(n) else shutil.which(n)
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
        proc = _open_app_window(url)
        if proc is None:
            webbrowser.open(url)
        while True:
            time.sleep(1)
            if proc is not None and proc.poll() is not None:
                break
            if time.time() - srv.last_ping > 20:
                break
        return 0
    finally:
        srv.shutdown()
        srv.server_close()


def self_test():
    """Headless smoke test: page renders, state API answers; no GUI."""
    html = render_html()
    for token in ("nav_discover", "confirmDeploy", "/api/deploy", "/api/chat",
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
        assert len(data["models"]) >= 20 and "hardware" in data
    finally:
        srv.shutdown()
        srv.server_close()
    print("self-test ok: deploy window page + state served")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    raise SystemExit(main())
