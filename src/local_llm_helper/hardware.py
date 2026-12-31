# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""硬件自动检测：CPU / 内存 / 显卡 / 显存 / 磁盘，跨三系统，零依赖。

修「自动检测不能用」（窗口版 exe 上尤其明显）：
- Windows 改为**单次** PowerShell JSON 查询（旧版连发 3 次，任一次
  超时/失败就静默返回空，界面还没任何提示）。
- ``stdin=DEVNULL`` + ``CREATE_NO_WINDOW``：--windowed 打包的 exe 没有
  控制台句柄，子进程继承无效句柄会失败或闪黑框。
- 强制 UTF-8 输出：中文 Windows 的 PowerShell 默认 GBK，旧代码按系统
  编码解码会崩，字段全空。
- CPU 注册表兜底（瞬间、不会超时）；显卡逐项兜底，一处失败不全空白。
- 显卡不再只取第一块：过滤虚拟显卡，优先独显；显存优先 nvidia-smi，
  其次注册表 qwMemorySize（AdapterRAM 超 4GB 会溢出，不可信）。
- 新增磁盘可用空间：部署前先查，免得下到一半失败。
"""
import json
import os
import platform
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Hardware:
    os_name: str
    cpu: str
    cpu_cores: int
    ram_gb: float
    gpu: str = "未检测到独显"
    vram_gb: float = 0.0
    apple_silicon: bool = False
    disk_free_gb: float = 0.0
    model: str = ""
    detected: bool = False
    gpus: list = field(default_factory=list)

    @property
    def effective_vram(self) -> float:
        """统一内存架构可当显存用（留 25% 给系统）。"""
        if self.apple_silicon:
            return round(self.ram_gb * 0.75, 1)
        return self.vram_gb


def _run(cmd, timeout=25):
    """Run a command, return stdout text; '' on any failure. Never raises."""
    kw = {}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        r = subprocess.run(cmd, shell=isinstance(cmd, str),
                           stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=timeout, **kw)
        return r.stdout.decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


def clean_name(name):
    s = re.sub(r"\s+", " ", str(name or "")).strip()
    s = s.replace("(R)", "").replace("(TM)", "").replace("®", "").replace("™", "")
    s = re.sub(r"\s+CPU\s*@.*$", "", s, flags=re.I)
    s = re.sub(r"\s*@\s*[\d.]+\s*GHz.*$", "", s, flags=re.I)
    return s.strip(" ;,")


_VIRTUAL_GPU = ("virtual", "basic display", "remote", "microsoft basic",
                "vmware", "virtualbox", "parsec", "idd", "citrix", "mtt s")
_DISCRETE = ("nvidia", "geforce", "rtx", "gtx", "quadro", "radeon rx",
             "radeon pro", "arc a", "arc b")


def _gpu_score(name, vram):
    low = name.lower()
    if any(v in low for v in _VIRTUAL_GPU):
        return -1
    score = vram * 10
    if any(d in low for d in _DISCRETE):
        score += 1000
    elif "radeon" in low or "arc" in low:
        score += 400
    elif "intel" in low or "uhd" in low or "iris" in low:
        score += 100
    return score


def pick_gpu(candidates):
    """candidates: [(name, vram_gb)] -> best (name, vram_gb)."""
    cleaned = [(clean_name(n), float(v or 0)) for n, v in candidates
               if clean_name(n)]
    if not cleaned:
        return "未检测到独显", 0.0
    real = [c for c in cleaned if _gpu_score(*c) >= 0] or cleaned
    return max(real, key=lambda c: _gpu_score(*c))


def _nvidia():
    out = _run(["nvidia-smi", "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits"], timeout=10)
    result = []
    for line in out.splitlines():
        name, _, mem = line.rpartition(",")
        if name.strip():
            try:
                result.append((name.strip(), round(float(mem) / 1024, 1)))
            except ValueError:
                result.append((name.strip(), 0.0))
    return result


def _disk_free_gb():
    for path in (Path.home(), Path.cwd()):
        try:
            return round(shutil.disk_usage(str(path)).free / 1024 ** 3, 1)
        except OSError:
            continue
    return 0.0


# ---------------------------------------------------------------- Windows
_PS_SCRIPT = r"""
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$ErrorActionPreference='SilentlyContinue'
$cs=Get-CimInstance Win32_ComputerSystem
$cpu=Get-CimInstance Win32_Processor | Select-Object -First 1
[pscustomobject]@{
 cpu=$cpu.Name
 cores=$cpu.NumberOfLogicalProcessors
 ram=[math]::Round($cs.TotalPhysicalMemory/1GB,1)
 model=(($cs.Manufacturer+' '+$cs.Model).Trim())
 gpu=@(Get-CimInstance Win32_VideoController | ForEach-Object {
   [pscustomobject]@{name=$_.Name; ram=$_.AdapterRAM}})
} | ConvertTo-Json -Compress -Depth 4
"""


def _win_registry_cpu():
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
        return clean_name(winreg.QueryValueEx(key, "ProcessorNameString")[0])
    except Exception:
        return ""


def _win_registry_vram():
    """{gpu name lower: vram GB} from display class keys (qwMemorySize
    is a true 64-bit size; Win32 AdapterRAM wraps above 4GB)."""
    result = {}
    try:
        import winreg
        base = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Class"
            r"\{4d36e968-e325-11ce-bfc1-08002be10318}")
        for i in range(winreg.QueryInfoKey(base)[0]):
            try:
                sub = winreg.OpenKey(base, winreg.EnumKey(base, i))
                name = winreg.QueryValueEx(sub, "DriverDesc")[0]
                size = winreg.QueryValueEx(
                    sub, "HardwareInformation.qwMemorySize")[0]
                if name and size:
                    result[str(name).lower()] = round(int(size) / 1024 ** 3, 1)
            except Exception:
                continue
    except Exception:
        pass
    return result


def parse_windows_json(text, registry_vram=None):
    """Parse the PowerShell JSON payload (testable, no subprocess)."""
    hw = {"cpu": "", "cores": 0, "ram_gb": 0.0, "model": "", "gpus": []}
    try:
        d = json.loads(text[text.index("{"):text.rindex("}") + 1])
    except Exception:
        return hw
    hw["cpu"] = clean_name(d.get("cpu"))
    hw["model"] = clean_name(d.get("model"))
    try:
        hw["cores"] = int(d.get("cores") or 0)
        hw["ram_gb"] = float(d.get("ram") or 0)
    except (TypeError, ValueError):
        pass
    reg = registry_vram or {}
    gpu = d.get("gpu") or []
    for item in (gpu if isinstance(gpu, list) else [gpu]):
        if isinstance(item, dict):
            name = clean_name(item.get("name"))
            vram = reg.get(name.lower(), 0.0)
            if not vram:
                try:
                    raw = int(item.get("ram") or 0)
                    # AdapterRAM is 32-bit and wraps/saturates near 4GB:
                    # only trust small values (integrated GPUs).
                    vram = round(raw / 1024 ** 3, 1) if 0 < raw < 3 * 1024 ** 3 else 0.0
                except (TypeError, ValueError):
                    vram = 0.0
        else:
            name, vram = clean_name(item), reg.get(clean_name(item).lower(), 0.0)
        if name:
            hw["gpus"].append((name, vram))
    return hw


def _detect_windows():
    data = parse_windows_json(
        _run(["powershell", "-NoProfile", "-NonInteractive",
              "-ExecutionPolicy", "Bypass", "-Command", _PS_SCRIPT],
             timeout=40),
        registry_vram=_win_registry_vram())
    if not data["cpu"]:
        data["cpu"] = _win_registry_cpu()
    if not data["gpus"]:
        names = _run("powershell -NoProfile -NonInteractive -Command "
                     "\"[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
                     "(Get-CimInstance Win32_VideoController).Name\""
                     ).splitlines()
        reg = _win_registry_vram()
        data["gpus"] = [(clean_name(n), reg.get(clean_name(n).lower(), 0.0))
                        for n in names if clean_name(n)]
    if not data["ram_gb"]:
        try:
            import ctypes

            class _MemStatus(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong),
                            ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            status = _MemStatus()
            status.dwLength = ctypes.sizeof(_MemStatus)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(
                    ctypes.byref(status)):
                data["ram_gb"] = round(status.ullTotalPhys / 1024 ** 3, 1)
        except Exception:
            pass
    return data


# ------------------------------------------------------------------ Linux
def _linux_data():
    data = {"cpu": "", "cores": 0, "ram_gb": 0.0, "model": "", "gpus": []}
    try:
        with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.lower().startswith("model name"):
                    data["cpu"] = clean_name(line.split(":", 1)[1])
                    break
    except OSError:
        pass
    if not data["cpu"]:
        m = re.search(r"Model name:\s*(.+)", _run("lscpu"))
        data["cpu"] = clean_name(m.group(1)) if m else clean_name(
            platform.processor())
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            m = re.search(r"MemTotal:\s*(\d+)", f.read())
        if m:
            data["ram_gb"] = round(int(m.group(1)) / 1024 ** 2, 1)
    except OSError:
        pass
    for line in _run("lspci").splitlines():
        if re.search(r"vga|3d controller|display controller", line, re.I):
            name = re.sub(r"^[\w:.]+\s+", "", line)
            name = re.sub(r"^.*controller:\s*", "", name, flags=re.I)
            data["gpus"].append((clean_name(name), _linux_vram(name)))
    try:
        data["model"] = clean_name(Path(
            "/sys/class/dmi/id/product_name").read_text(
                encoding="utf-8", errors="replace"))
    except OSError:
        pass
    return data


def _linux_vram(gpu_name):
    """AMD amdgpu exposes total VRAM in sysfs; match roughly by vendor."""
    if "amd" not in gpu_name.lower() and "radeon" not in gpu_name.lower():
        return 0.0
    try:
        for path in Path("/sys/class/drm").glob("card*/device/mem_info_vram_total"):
            size = int(path.read_text().strip())
            if size:
                return round(size / 1024 ** 3, 1)
    except (OSError, ValueError):
        pass
    return 0.0


# ------------------------------------------------------------------ macOS
def _mac_data():
    data = {"cpu": clean_name(_run("sysctl -n machdep.cpu.brand_string")),
            "cores": 0, "ram_gb": 0.0,
            "model": clean_name(_run("sysctl -n hw.model")), "gpus": []}
    mem = _run("sysctl -n hw.memsize")
    if mem.isdigit():
        data["ram_gb"] = round(int(mem) / 1024 ** 3, 1)
    chips = re.findall(r"Chipset Model:\s*(.+)",
                       _run("system_profiler SPDisplaysDataType", timeout=30))
    data["gpus"] = [(clean_name(c), 0.0) for c in chips]
    if not data["gpus"] and data["cpu"]:
        data["gpus"] = [(data["cpu"], 0.0)]
    return data


def detect() -> Hardware:
    """Auto-detect this computer. Never raises; ``detected`` says whether
    at least CPU or GPU was found so the UI can warn instead of guessing."""
    system = platform.system()
    os_name = {"Windows": "Windows", "Darwin": "macOS"}.get(system, system)
    try:
        if system == "Windows":
            data = _detect_windows()
        elif system == "Darwin":
            data = _mac_data()
        elif system == "Linux":
            data = _linux_data()
        else:
            data = {"cpu": clean_name(platform.processor()), "cores": 0,
                    "ram_gb": 0.0, "model": "", "gpus": []}
    except Exception:
        data = {"cpu": "", "cores": 0, "ram_gb": 0.0, "model": "", "gpus": []}
    # nvidia-smi is authoritative for NVIDIA name + VRAM when present.
    nvidia = _nvidia()
    if nvidia:
        others = [g for g in data["gpus"]
                  if "nvidia" not in g[0].lower()
                  and "geforce" not in g[0].lower()
                  and "rtx" not in g[0].lower()]
        data["gpus"] = nvidia + others
    gpu, vram = pick_gpu(data["gpus"])
    cpu = data["cpu"] or clean_name(platform.processor()) or platform.machine()
    return Hardware(
        os_name=os_name, cpu=cpu,
        cpu_cores=data["cores"] or os.cpu_count() or 0,
        ram_gb=data["ram_gb"], gpu=gpu, vram_gb=vram,
        apple_silicon=(system == "Darwin" and platform.machine() == "arm64"),
        disk_free_gb=_disk_free_gb(), model=data["model"],
        detected=bool(data["cpu"] or data["gpus"]),
        gpus=[{"name": n, "vram_gb": v} for n, v in data["gpus"]])
