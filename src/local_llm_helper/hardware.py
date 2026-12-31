"""硬件检测：内存 / 显存 / CPU，跨 Windows、macOS、Linux，零依赖。"""
import os
import platform
import re
import subprocess
from dataclasses import dataclass


@dataclass
class Hardware:
    os_name: str
    cpu: str
    cpu_cores: int
    ram_gb: float
    gpu: str = "未检测到独显"
    vram_gb: float = 0.0
    apple_silicon: bool = False

    @property
    def effective_vram(self) -> float:
        """苹果统一内存可当显存用（留 25% 给系统）。"""
        if self.apple_silicon:
            return round(self.ram_gb * 0.75, 1)
        return self.vram_gb


def _run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=15).stdout
    except Exception:
        return ""


def _ram_gb() -> float:
    system = platform.system()
    if system == "Windows":
        out = _run(["powershell", "-NoProfile", "-Command",
                    "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"])
        digits = re.sub(r"\D", "", out)
        return round(int(digits) / 1024**3, 1) if digits else 0.0
    if system == "Darwin":
        out = _run(["sysctl", "-n", "hw.memsize"])
        return round(int(out.strip()) / 1024**3, 1) if out.strip().isdigit() else 0.0
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal"):
                    return round(int(line.split()[1]) / 1024**2, 1)
    except OSError:
        pass
    return 0.0


def _gpu():
    """返回 (gpu名, 显存GB)。优先 nvidia-smi。"""
    out = _run(["nvidia-smi", "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits"])
    if out.strip():
        first = out.strip().splitlines()[0]
        name, _, mem = first.rpartition(",")
        try:
            return name.strip(), round(float(mem.strip()) / 1024, 1)
        except ValueError:
            return name.strip(), 0.0
    system = platform.system()
    if system == "Darwin":
        chip = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
        return (chip or "Apple Silicon"), 0.0
    if system == "Windows":
        out = _run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_VideoController | "
                    "Select-Object -First 1 -ExpandProperty Name"])
        if out.strip():
            return out.strip().splitlines()[0], 0.0
    out = _run(["lspci"])
    for line in out.splitlines():
        if "VGA" in line or "3D controller" in line:
            return line.split(":", 2)[-1].strip(), 0.0
    return "未检测到独显", 0.0


def detect() -> Hardware:
    system = platform.system()
    os_name = {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}.get(system, system)
    cpu = platform.processor() or platform.machine()
    if system == "Darwin":
        cpu = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip() or cpu
    elif system == "Linux":
        try:
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if line.startswith("model name"):
                        cpu = line.split(":", 1)[1].strip()
                        break
        except OSError:
            pass
    gpu, vram = _gpu()
    apple = system == "Darwin" and platform.machine() == "arm64"
    return Hardware(os_name=os_name, cpu=cpu, cpu_cores=os.cpu_count() or 0,
                    ram_gb=_ram_gb(), gpu=gpu, vram_gb=vram, apple_silicon=apple)
