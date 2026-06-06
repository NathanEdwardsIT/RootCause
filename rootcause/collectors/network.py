"""Network configuration and connectivity collectors."""

from __future__ import annotations

import socket
import subprocess
from typing import Any

import psutil

from rootcause.collectors.base import BaseCollector


class NetworkCollector(BaseCollector):
    name = "network"

    def collect(self) -> dict[str, Any]:
        return {
            "interfaces": self._collect_interfaces(),
            "connectivity": self._collect_connectivity(),
            "dns": self._collect_dns(),
            "routing": self._collect_routing(),
        }

    def _collect_interfaces(self) -> list[dict]:
        interfaces = []
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        for name, addr_list in addrs.items():
            iface = {"name": name, "addresses": [], "is_up": stats.get(name, {}).isup if name in stats else False}
            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    iface["addresses"].append({
                        "type": "IPv4",
                        "address": addr.address,
                        "netmask": addr.netmask,
                    })
                elif hasattr(socket, "AF_INET6") and addr.family == socket.AF_INET6:
                    iface["addresses"].append({"type": "IPv6", "address": addr.address})
            if iface["addresses"]:
                interfaces.append(iface)
        return interfaces

    def _collect_connectivity(self) -> dict:
        results = {}
        targets = [
            ("gateway", "8.8.8.8"),
            ("dns_google", "8.8.8.8"),
            ("dns_cloudflare", "1.1.1.1"),
        ]
        for label, host in targets:
            try:
                result = subprocess.run(
                    ["ping", "-n", "2", "-w", "2000", host],
                    capture_output=True, text=True, timeout=8,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
                results[label] = {
                    "reachable": result.returncode == 0,
                    "output": result.stdout[-200:] if result.stdout else "",
                }
            except Exception as exc:
                results[label] = {"reachable": False, "error": str(exc)}
        return results

    def _collect_dns(self) -> dict:
        dns_info = {"servers": [], "cache_flush_available": True}
        try:
            result = subprocess.run(
                ["ipconfig", "/all"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            for line in result.stdout.splitlines():
                if "DNS Servers" in line:
                    parts = line.split(":", 1)
                    if len(parts) > 1 and parts[1].strip():
                        dns_info["servers"].append(parts[1].strip())
                elif line.strip() and dns_info["servers"] and "." in line.strip() and ":" not in line[:5]:
                    candidate = line.strip()
                    if candidate[0].isdigit():
                        dns_info["servers"].append(candidate)
        except Exception:
            pass
        return dns_info

    def _collect_routing(self) -> list[dict]:
        routes = []
        try:
            result = subprocess.run(
                ["route", "print"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            for line in result.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[0][0].isdigit():
                    routes.append({
                        "destination": parts[0],
                        "netmask": parts[1],
                        "gateway": parts[2],
                        "interface": parts[3] if len(parts) > 3 else "",
                    })
        except Exception:
            pass
        return routes[:20]
