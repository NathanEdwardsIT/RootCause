"""Hardware, storage, SMART, temperature, and driver collectors."""

from __future__ import annotations

import subprocess
from typing import Any

import psutil

from rootcause.collectors.base import BaseCollector


class HardwareCollector(BaseCollector):
    name = "hardware"

    def collect(self) -> dict[str, Any]:
        return {
            "disks": self._collect_disks(),
            "smart": self._collect_smart(),
            "temperatures": self._collect_temperatures(),
            "drivers": self._collect_drivers(),
            "battery": self._collect_battery(),
            "wmi_hardware": self._collect_wmi(),
        }

    def _collect_disks(self) -> list[dict]:
        disks = []
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append({
                    "device": part.device,
                    "mountpoint": part.mountpoint,
                    "fstype": part.fstype,
                    "total_gb": round(usage.total / (1024 ** 3), 2),
                    "used_gb": round(usage.used / (1024 ** 3), 2),
                    "free_gb": round(usage.free / (1024 ** 3), 2),
                    "used_percent": usage.percent,
                })
            except PermissionError:
                continue
        return disks

    def _collect_smart(self) -> list[dict]:
        smart_data = []
        try:
            result = subprocess.run(
                ["wmic", "diskdrive", "get", "Model,Status,Size,InterfaceType"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
            if len(lines) > 1:
                for line in lines[1:]:
                    parts = line.split()
                    if parts:
                        smart_data.append({
                            "raw": line,
                            "status": "OK" if "OK" in line.upper() else "Unknown",
                        })
        except Exception:
            pass
        return smart_data

    def _collect_temperatures(self) -> dict:
        temps = {}
        try:
            if hasattr(psutil, "sensors_temperatures"):
                sensor_temps = psutil.sensors_temperatures()
                for name, entries in sensor_temps.items():
                    temps[name] = [
                        {"label": e.label or "core", "current": e.current, "high": e.high}
                        for e in entries
                    ]
        except Exception:
            pass

        if not temps:
            try:
                import wmi
                w = wmi.WMI(namespace="root\\wmi")
                for sensor in w.MSAcpi_ThermalZoneTemperature():
                    celsius = (sensor.CurrentTemperature / 10.0) - 273.15
                    temps.setdefault("acpi", []).append({"current": round(celsius, 1)})
            except Exception:
                pass
        return temps

    def _collect_drivers(self) -> list[dict]:
        drivers = []
        try:
            result = subprocess.run(
                ["driverquery", "/fo", "csv", "/v"],
                capture_output=True, text=True, timeout=20,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            lines = result.stdout.strip().splitlines()
            if len(lines) > 1:
                for line in lines[1:51]:
                    parts = [p.strip('"') for p in line.split('","')]
                    if len(parts) >= 4:
                        drivers.append({
                            "name": parts[0],
                            "display_name": parts[1] if len(parts) > 1 else "",
                            "type": parts[2] if len(parts) > 2 else "",
                            "state": parts[3] if len(parts) > 3 else "",
                        })
        except Exception:
            pass
        return drivers

    def _collect_battery(self) -> dict | None:
        try:
            bat = psutil.sensors_battery()
            if bat is None:
                return None
            return {
                "percent": bat.percent,
                "plugged_in": bat.power_plugged,
                "secs_left": bat.secsleft if bat.secsleft != psutil.POWER_TIME_UNLIMITED else None,
            }
        except Exception:
            return None

    def _collect_wmi(self) -> dict:
        info = {}
        try:
            import wmi
            w = wmi.WMI()
            for cs in w.Win32_ComputerSystem():
                info["manufacturer"] = cs.Manufacturer
                info["model"] = cs.Model
                info["total_ram_gb"] = round(int(cs.TotalPhysicalMemory) / (1024 ** 3), 2)
            for proc in w.Win32_Processor():
                info["cpu_name"] = proc.Name.strip()
                info["cpu_cores"] = proc.NumberOfCores
            for gpu in w.Win32_VideoController():
                info.setdefault("gpus", []).append({
                    "name": gpu.Name,
                    "driver_version": gpu.DriverVersion,
                    "vram_mb": round(int(gpu.AdapterRAM or 0) / (1024 ** 2), 0) if gpu.AdapterRAM else None,
                })
            for bios in w.Win32_BIOS():
                info["bios_version"] = bios.SMBIOSBIOSVersion
        except Exception as exc:
            info["error"] = str(exc)
        return info
