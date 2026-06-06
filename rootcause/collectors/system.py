"""CPU, RAM, processes, services, and startup collectors."""

from __future__ import annotations

import platform
import subprocess
from typing import Any

import psutil

from rootcause.collectors.base import BaseCollector


class SystemCollector(BaseCollector):
    name = "system"

    def collect(self) -> dict[str, Any]:
        return {
            "os": self._collect_os(),
            "cpu": self._collect_cpu(),
            "memory": self._collect_memory(),
            "processes": self._collect_processes(),
            "services": self._collect_services(),
            "startup": self._collect_startup(),
        }

    def _collect_os(self) -> dict:
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "hostname": platform.node(),
            "boot_time": psutil.boot_time(),
        }

    def _collect_cpu(self) -> dict:
        freq = psutil.cpu_freq()
        return {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=0.5),
            "per_cpu": psutil.cpu_percent(interval=0.3, percpu=True),
            "frequency_mhz": freq.current if freq else None,
            "max_frequency_mhz": freq.max if freq else None,
        }

    def _collect_memory(self) -> dict:
        vm = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "total_gb": round(vm.total / (1024 ** 3), 2),
            "available_gb": round(vm.available / (1024 ** 3), 2),
            "used_percent": vm.percent,
            "swap_total_gb": round(swap.total / (1024 ** 3), 2),
            "swap_used_percent": swap.percent,
        }

    def _collect_processes(self) -> list[dict]:
        procs = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
            try:
                info = proc.info
                if info["cpu_percent"] and info["cpu_percent"] > 0.5:
                    procs.append({
                        "pid": info["pid"],
                        "name": info["name"],
                        "cpu_percent": round(info["cpu_percent"] or 0, 1),
                        "memory_percent": round(info["memory_percent"] or 0, 1),
                        "status": info["status"],
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        procs.sort(key=lambda p: p["cpu_percent"], reverse=True)
        return procs[:25]

    def _collect_services(self) -> list[dict]:
        services = []
        try:
            result = subprocess.run(
                ["sc", "query", "type=", "service", "state=", "all"],
                capture_output=True, text=True, timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            current = {}
            for line in result.stdout.splitlines():
                line = line.strip()
                if line.startswith("SERVICE_NAME:"):
                    if current.get("name"):
                        services.append(current)
                    current = {"name": line.split(":", 1)[1].strip()}
                elif line.startswith("STATE"):
                    parts = line.split()
                    current["state"] = parts[1] if len(parts) > 1 else "UNKNOWN"
            if current.get("name"):
                services.append(current)
        except Exception:
            pass

        stopped_critical = [
            s for s in services
            if s.get("state") == "STOPPED" and any(
                kw in s.get("name", "").lower()
                for kw in ("wuauserv", "bits", "cryptsvc", "dhcp", "dns", "eventlog")
            )
        ]
        return {
            "total": len(services),
            "stopped": sum(1 for s in services if s.get("state") == "STOPPED"),
            "running": sum(1 for s in services if s.get("state") == "RUNNING"),
            "stopped_critical": stopped_critical[:10],
        }

    def _collect_startup(self) -> list[dict]:
        startup = []
        try:
            import winreg
            paths = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            ]
            for hive, path in paths:
                try:
                    key = winreg.OpenKey(hive, path)
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            startup.append({"name": name, "command": value, "hive": "HKCU" if hive == winreg.HKEY_CURRENT_USER else "HKLM"})
                            i += 1
                        except OSError:
                            break
                    winreg.CloseKey(key)
                except OSError:
                    continue
        except ImportError:
            pass
        return startup
