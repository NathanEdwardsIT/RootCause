"""Installed applications, Windows Update, and security collectors."""

from __future__ import annotations

import subprocess
from typing import Any

from rootcause.collectors.base import BaseCollector


class SoftwareCollector(BaseCollector):
    name = "software"

    def collect(self) -> dict[str, Any]:
        return {
            "installed_apps": self._collect_installed_apps(),
            "windows_update": self._collect_windows_update(),
            "security": self._collect_security(),
            "firewall": self._collect_firewall(),
        }

    def _collect_installed_apps(self) -> list[dict]:
        apps = []
        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*,"
                    "HKLM:\\Software\\Wow6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* "
                    "| Where-Object DisplayName "
                    "| Select-Object DisplayName, DisplayVersion, Publisher "
                    "| ConvertTo-Json -Compress",
                ],
                capture_output=True, text=True, timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip():
                import json
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for app in data[:50]:
                    apps.append({
                        "name": app.get("DisplayName", ""),
                        "version": app.get("DisplayVersion", ""),
                        "publisher": app.get("Publisher", ""),
                    })
        except Exception:
            pass
        return apps

    def _collect_windows_update(self) -> dict:
        info = {"status": "unknown", "pending_updates": 0, "last_check": None}
        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "(New-Object -ComObject Microsoft.Update.AutoUpdate).Results "
                    "| Select-Object -ExpandProperty LastSearchSuccessDate",
                ],
                capture_output=True, text=True, timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip():
                info["last_check"] = result.stdout.strip()
                info["status"] = "checked"
        except Exception:
            pass

        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "$s = New-Object -ComObject Microsoft.Update.Session; "
                    "$r = $s.CreateUpdateSearcher().Search('IsInstalled=0'); "
                    "$r.Updates.Count",
                ],
                capture_output=True, text=True, timeout=20,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip().isdigit():
                info["pending_updates"] = int(result.stdout.strip())
        except Exception:
            pass
        return info

    def _collect_security(self) -> dict:
        security = {
            "defender_enabled": None,
            "realtime_protection": None,
            "firewall_enabled": None,
        }
        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "Get-MpComputerStatus | Select-Object "
                    "AntivirusEnabled, RealTimeProtectionEnabled, AMServiceEnabled "
                    "| ConvertTo-Json -Compress",
                ],
                capture_output=True, text=True, timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip():
                import json
                data = json.loads(result.stdout)
                security["defender_enabled"] = data.get("AntivirusEnabled")
                security["realtime_protection"] = data.get("RealTimeProtectionEnabled")
        except Exception:
            pass
        return security

    def _collect_firewall(self) -> dict:
        fw = {"domain": None, "private": None, "public": None}
        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "Get-NetFirewallProfile | Select-Object Name, Enabled "
                    "| ConvertTo-Json -Compress",
                ],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip():
                import json
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for profile in data:
                    fw[profile.get("Name", "").lower()] = profile.get("Enabled")
        except Exception:
            pass
        return fw
