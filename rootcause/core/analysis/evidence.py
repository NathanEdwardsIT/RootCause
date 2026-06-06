"""Evidence collection and analysis for diagnostic workflows."""

from __future__ import annotations

from typing import Any


class EvidenceAnalyzer:
    """Extracts and analyzes evidence from system snapshots."""

    def collect_evidence(self, snapshot: dict, keys: list[str]) -> dict[str, Any]:
        evidence = {}
        for key in keys:
            parts = key.split(".")
            value = snapshot
            for part in parts:
                if isinstance(value, dict):
                    value = value.get(part, {})
                else:
                    value = {}
                    break
            evidence[key] = self._analyze_key(key, value, snapshot)
        return evidence

    def _analyze_key(self, key: str, value: Any, snapshot: dict) -> dict:
        result = {"raw": value, "issues": []}
        if key == "network.interfaces":
            result["issues"].extend(self._check_interfaces(value))
        elif key == "network.connectivity":
            result["issues"].extend(self._check_connectivity(value))
        elif key == "network.dns":
            result["issues"].extend(self._check_dns(value))
        elif key == "system.cpu":
            result["issues"].extend(self._check_cpu(value))
        elif key == "system.memory":
            result["issues"].extend(self._check_memory(value))
        elif key == "system.processes":
            result["issues"].extend(self._check_processes(value))
        elif key == "system.startup":
            result["issues"].extend(self._check_startup(value))
        elif key == "hardware.disks":
            result["issues"].extend(self._check_disks(value))
        elif key == "events.system" or key == "events.application":
            result["issues"].extend(self._check_events(value))
        elif key == "software.security":
            result["issues"].extend(self._check_security(value))
        elif key == "software.windows_update":
            result["issues"].extend(self._check_updates(value))
        elif key == "hardware.temperatures":
            result["issues"].extend(self._check_temperatures(value))
        elif key == "hardware.battery":
            result["issues"].extend(self._check_battery(value))
        elif key == "hardware.drivers":
            result["issues"].extend(self._check_drivers(value))
        elif key == "hardware.smart":
            result["issues"].extend(self._check_smart(value))
        elif key == "system.services":
            result["issues"].extend(self._check_services(value))
        elif key == "software.firewall":
            result["issues"].extend(self._check_firewall(value))
        return result

    def analyze(self, analyzer_name: str, snapshot: dict,
                evidence: dict) -> dict[str, Any]:
        analyzers = {
            "network_adapter": self._analyze_network_adapter,
            "network_no_internet": self._analyze_network_no_internet,
            "network_slow": self._analyze_network_slow,
            "wifi_issues": self._analyze_wifi_issues,
            "dns_issues": self._analyze_dns,
            "vpn_issues": self._analyze_vpn_issues,
            "security_status": self._analyze_security,
            "security": self._analyze_security,
            "defender_disabled": self._analyze_defender_disabled,
            "firewall_disabled": self._analyze_firewall_disabled,
            "malware_suspected": self._analyze_malware_suspected,
            "suspicious_activity": self._analyze_suspicious_activity,
            "performance": self._analyze_performance,
            "high_cpu": self._analyze_high_cpu,
            "high_memory": self._analyze_high_memory,
            "slow_boot": self._analyze_slow_boot,
            "storage": self._analyze_storage,
            "network": self._analyze_network,
            "stability": self._analyze_stability,
            "bsod_analysis": self._analyze_bsod,
            "windows_update": self._analyze_windows_update,
            "boot_issues": self._analyze_boot_issues,
            "activation_issues": self._analyze_activation,
            "drive_failure": self._analyze_drive_failure,
            "ram_issues": self._analyze_ram_issues,
            "gpu_issues": self._analyze_gpu_issues,
            "usb_issues": self._analyze_usb_issues,
            "thermal_hardware": self._analyze_thermal,
            "thermal_overheating": self._analyze_thermal,
            "thermal_throttling": self._analyze_thermal_throttling,
            "fan_noise": self._analyze_fan_noise,
            "gaming_fps": self._analyze_gaming_fps,
            "gaming_stutter": self._analyze_gaming_stutter,
            "gaming_crashes": self._analyze_gaming_crashes,
            "input_lag": self._analyze_input_lag,
            "shader_errors": self._analyze_shader_errors,
            "audio_no_sound": self._analyze_audio,
            "audio_crackling": self._analyze_audio_crackling,
            "audio_wrong_device": self._analyze_audio,
            "microphone_issues": self._analyze_microphone,
            "display_no_signal": self._analyze_display,
            "display_resolution": self._analyze_display,
            "display_flickering": self._analyze_display,
            "display_color": self._analyze_display,
            "printer_issues": self._analyze_printer,
            "keyboard_mouse": self._analyze_usb_issues,
            "webcam_issues": self._analyze_webcam,
            "bluetooth_issues": self._analyze_bluetooth,
            "browser_slow": self._analyze_browser_slow,
            "browser_crashes": self._analyze_browser_crashes,
            "browser_extensions": self._analyze_browser_extensions,
            "browser_cache": self._analyze_browser_cache,
            "app_crashes": self._analyze_app_crashes,
            "wont_install": self._analyze_wont_install,
            "licensing_issues": self._analyze_licensing,
            "compatibility_issues": self._analyze_compatibility,
            "battery_drain": self._analyze_battery_drain,
            "battery_not_charging": self._analyze_battery_not_charging,
            "battery_health": self._analyze_battery_health,
            "general_investigation": self._analyze_general_investigation,
            "recent_changes": self._analyze_recent_changes,
            "intermittent_issues": self._analyze_intermittent,
        }
        fn = analyzers.get(analyzer_name, self._analyze_generic)
        return fn(snapshot, evidence)

    def _check_interfaces(self, interfaces: Any) -> list[dict]:
        issues = []
        if not interfaces:
            issues.append({
                "title": "No network interfaces detected",
                "description": "No active network adapters found",
                "severity": "critical", "confidence": 0.9,
            })
            return issues
        active = [i for i in interfaces if i.get("is_up") and i.get("addresses")]
        if not active:
            issues.append({
                "title": "All network adapters are down",
                "description": "No network adapter is currently active",
                "severity": "critical", "confidence": 0.85,
            })
        return issues

    def _check_connectivity(self, connectivity: Any) -> list[dict]:
        issues = []
        if not connectivity:
            return issues
        for target, result in connectivity.items():
            if isinstance(result, dict) and not result.get("reachable"):
                issues.append({
                    "title": f"Cannot reach {target}",
                    "description": f"Ping to {target} failed",
                    "severity": "warning", "confidence": 0.7,
                })
        return issues

    def _check_dns(self, dns: Any) -> list[dict]:
        issues = []
        if isinstance(dns, dict) and not dns.get("servers"):
            issues.append({
                "title": "No DNS servers configured",
                "description": "System has no DNS server addresses",
                "severity": "warning", "confidence": 0.8,
            })
        return issues

    def _check_cpu(self, cpu: Any) -> list[dict]:
        issues = []
        if isinstance(cpu, dict) and cpu.get("usage_percent", 0) > 85:
            issues.append({
                "title": "High CPU usage",
                "description": f"CPU at {cpu['usage_percent']}%",
                "severity": "warning", "confidence": 0.8,
            })
        return issues

    def _check_memory(self, memory: Any) -> list[dict]:
        issues = []
        if isinstance(memory, dict) and memory.get("used_percent", 0) > 85:
            issues.append({
                "title": "High memory usage",
                "description": f"RAM at {memory['used_percent']}%",
                "severity": "warning", "confidence": 0.8,
            })
        return issues

    def _check_processes(self, processes: Any) -> list[dict]:
        issues = []
        if isinstance(processes, list):
            for proc in processes[:5]:
                if proc.get("cpu_percent", 0) > 30:
                    issues.append({
                        "title": f"High CPU: {proc.get('name', 'unknown')}",
                        "description": f"Using {proc['cpu_percent']}% CPU",
                        "severity": "info", "confidence": 0.6,
                    })
        return issues

    def _check_startup(self, startup: Any) -> list[dict]:
        issues = []
        if isinstance(startup, list) and len(startup) > 15:
            issues.append({
                "title": "Excessive startup programs",
                "description": f"{len(startup)} programs launch at startup",
                "severity": "warning", "confidence": 0.75,
            })
        return issues

    def _check_disks(self, disks: Any) -> list[dict]:
        issues = []
        if isinstance(disks, list):
            for disk in disks:
                if disk.get("used_percent", 0) > 90:
                    issues.append({
                        "title": f"Disk nearly full: {disk.get('mountpoint', '')}",
                        "description": f"{disk['used_percent']}% used, only {disk.get('free_gb', 0)} GB free",
                        "severity": "warning", "confidence": 0.85,
                    })
        return issues

    def _check_events(self, events_data: Any) -> list[dict]:
        issues = []
        if not isinstance(events_data, dict):
            return issues
        levels = events_data.get("level_counts", {})
        critical = levels.get("Critical", 0) + levels.get("Error", 0)
        if critical > 5:
            issues.append({
                "title": f"{critical} critical/error events",
                "description": "Multiple critical or error events in recent logs",
                "severity": "warning", "confidence": 0.7,
            })
        return issues

    def _check_security(self, security: Any) -> list[dict]:
        issues = []
        if isinstance(security, dict):
            if security.get("defender_enabled") is False:
                issues.append({
                    "title": "Windows Defender disabled",
                    "description": "Real-time antivirus protection is off",
                    "severity": "critical", "confidence": 0.95,
                })
            if security.get("realtime_protection") is False:
                issues.append({
                    "title": "Real-time protection disabled",
                    "description": "Windows Defender real-time scanning is off",
                    "severity": "critical", "confidence": 0.9,
                })
        return issues

    def _check_updates(self, updates: Any) -> list[dict]:
        issues = []
        if isinstance(updates, dict):
            pending = updates.get("pending_updates", 0)
            if pending > 5:
                issues.append({
                    "title": f"{pending} pending Windows updates",
                    "description": "Multiple updates waiting to be installed",
                    "severity": "info", "confidence": 0.6,
                })
            if updates.get("status") == "unknown":
                issues.append({
                    "title": "Windows Update status unknown",
                    "description": "Unable to verify update service health",
                    "severity": "warning", "confidence": 0.5,
                })
        return issues

    def _check_temperatures(self, temps: Any) -> list[dict]:
        issues = []
        if isinstance(temps, dict):
            for sensor, readings in temps.items():
                if isinstance(readings, list):
                    for r in readings:
                        temp = r.get("current", 0)
                        if temp > 90:
                            issues.append({
                                "title": f"Critical temperature: {sensor}",
                                "description": f"Reading {temp}°C — risk of thermal damage",
                                "severity": "critical", "confidence": 0.9,
                            })
                        elif temp > 80:
                            issues.append({
                                "title": f"High temperature: {sensor}",
                                "description": f"Reading {temp}°C — thermal throttling likely",
                                "severity": "warning", "confidence": 0.8,
                            })
        return issues

    def _check_battery(self, battery: Any) -> list[dict]:
        issues = []
        if battery is None:
            issues.append({
                "title": "No battery detected",
                "description": "System may be a desktop or battery not recognized",
                "severity": "info", "confidence": 0.5,
            })
        elif isinstance(battery, dict):
            pct = battery.get("percent", 100)
            if not battery.get("plugged_in") and pct < 20:
                issues.append({
                    "title": f"Low battery: {pct}%",
                    "description": "Battery critically low and not charging",
                    "severity": "warning", "confidence": 0.8,
                })
            if battery.get("plugged_in") and pct < 95 and pct > 0:
                issues.append({
                    "title": f"Battery not fully charging: {pct}%",
                    "description": "Plugged in but battery not reaching full charge",
                    "severity": "warning", "confidence": 0.7,
                })
        return issues

    def _check_drivers(self, drivers: Any) -> list[dict]:
        issues = []
        if isinstance(drivers, list):
            stopped = [d for d in drivers if d.get("state", "").upper() == "STOPPED"]
            if stopped:
                issues.append({
                    "title": f"{len(stopped)} stopped drivers",
                    "description": "Device drivers in stopped state may cause hardware failures",
                    "severity": "warning", "confidence": 0.7,
                })
        return issues

    def _check_smart(self, smart: Any) -> list[dict]:
        issues = []
        if isinstance(smart, list):
            for entry in smart:
                if entry.get("status", "").upper() not in ("OK", "UNKNOWN", ""):
                    issues.append({
                        "title": "Drive health concern",
                        "description": entry.get("raw", "SMART status not OK"),
                        "severity": "critical", "confidence": 0.85,
                    })
        return issues

    def _check_services(self, services: Any) -> list[dict]:
        issues = []
        if isinstance(services, dict):
            critical = services.get("stopped_critical", [])
            if critical:
                issues.append({
                    "title": f"{len(critical)} critical services stopped",
                    "description": ", ".join(s.get("name", "") for s in critical[:3]),
                    "severity": "critical", "confidence": 0.85,
                })
            stopped = services.get("stopped", 0)
            if stopped > 50:
                issues.append({
                    "title": f"{stopped} services stopped",
                    "description": "Unusually high number of stopped services",
                    "severity": "info", "confidence": 0.5,
                })
        return issues

    def _check_firewall(self, fw: Any) -> list[dict]:
        issues = []
        if isinstance(fw, dict):
            for profile, enabled in fw.items():
                if enabled is False:
                    issues.append({
                        "title": f"Firewall disabled: {profile}",
                        "description": "Windows Firewall is off for this profile",
                        "severity": "critical", "confidence": 0.9,
                    })
        return issues

    def _result_from_findings(self, findings: list[dict], root_cause: str,
                               confidence: float, resolutions: list[str]) -> dict:
        if findings:
            return {"root_cause": root_cause, "confidence": confidence,
                    "findings": findings, "resolutions": resolutions}
        return {"root_cause": f"No issues detected for: {root_cause}",
                "confidence": 0.25, "findings": [], "resolutions": ["No action required"]}

    def _gather_all_findings(self, snapshot: dict) -> list[dict]:
        findings = []
        sys = snapshot.get("system", {})
        hw = snapshot.get("hardware", {})
        sw = snapshot.get("software", {})
        net = snapshot.get("network", {})
        events = snapshot.get("events", {})
        checks = [
            self._check_cpu(sys.get("cpu", {})),
            self._check_memory(sys.get("memory", {})),
            self._check_disks(hw.get("disks", [])),
            self._check_security(sw.get("security", {})),
            self._check_connectivity(net.get("connectivity", {})),
            self._check_events(events.get("system", {})),
            self._check_temperatures(hw.get("temperatures", {})),
        ]
        for group in checks:
            findings.extend(group)
        return findings

    def _analyze_network_adapter(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        net = snapshot.get("network", {})
        interfaces = net.get("interfaces", [])
        active = [i for i in interfaces if i.get("is_up")]
        if not active:
            return {
                "root_cause": "Network adapter disabled or not connected",
                "confidence": 0.85,
                "findings": [{"title": "No active network adapter", "description": "", "severity": "critical", "confidence": 0.85}],
                "resolutions": ["Enable network adapter", "Check cable/Wi-Fi", "Update network driver"],
            }
        return {"root_cause": "Network adapter appears functional", "confidence": 0.4, "findings": findings}

    def _analyze_dns(self, snapshot: dict, evidence: dict) -> dict:
        net = snapshot.get("network", {})
        conn = net.get("connectivity", {})
        dns = net.get("dns", {})
        if conn.get("gateway", {}).get("reachable") and not conn.get("dns_google", {}).get("reachable"):
            return {
                "root_cause": "DNS resolution failure - gateway reachable but DNS failing",
                "confidence": 0.85,
                "resolutions": ["Flush DNS cache", "Change DNS servers", "Reset network stack"],
            }
        return {"root_cause": "Possible DNS misconfiguration", "confidence": 0.6, "resolutions": ["Flush DNS cache"]}

    def _analyze_security(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_security(snapshot.get("software", {}).get("security", {}))
        fw = snapshot.get("software", {}).get("firewall", {})
        for profile, enabled in fw.items():
            if enabled is False:
                findings.append({
                    "title": f"Firewall disabled ({profile})",
                    "description": "Windows Firewall is turned off",
                    "severity": "critical", "confidence": 0.9,
                })
        if findings:
            return {
                "root_cause": "Security protections disabled or misconfigured",
                "confidence": 0.9,
                "findings": findings,
                "resolutions": ["Enable Windows Defender", "Enable Windows Firewall", "Run security scan"],
            }
        return {"root_cause": "Security configuration appears healthy", "confidence": 0.3, "findings": []}

    def _analyze_performance(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        sys = snapshot.get("system", {})
        findings.extend(self._check_cpu(sys.get("cpu", {})))
        findings.extend(self._check_memory(sys.get("memory", {})))
        findings.extend(self._check_processes(sys.get("processes", [])))
        if findings:
            return {
                "root_cause": "System performance degraded due to resource pressure",
                "confidence": 0.75,
                "findings": findings,
                "resolutions": ["Close unnecessary programs", "Disable startup items", "Check for malware"],
            }
        return {"root_cause": "Performance within normal parameters", "confidence": 0.2, "findings": []}

    def _analyze_storage(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_disks(snapshot.get("hardware", {}).get("disks", []))
        if findings:
            return {
                "root_cause": "Storage space critically low or drive health concern",
                "confidence": 0.8,
                "findings": findings,
                "resolutions": ["Free disk space", "Run disk cleanup", "Check drive health"],
            }
        return {"root_cause": "Storage healthy", "confidence": 0.2, "findings": []}

    def _analyze_network(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        net = snapshot.get("network", {})
        findings.extend(self._check_interfaces(net.get("interfaces", [])))
        findings.extend(self._check_connectivity(net.get("connectivity", {})))
        if findings:
            return {
                "root_cause": "Network connectivity issues detected",
                "confidence": 0.75,
                "findings": findings,
                "resolutions": ["Reset network stack", "Update drivers", "Check physical connection"],
            }
        return {"root_cause": "Network healthy", "confidence": 0.2, "findings": []}

    def _analyze_stability(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        events = snapshot.get("events", {})
        findings.extend(self._check_events(events.get("system", {})))
        findings.extend(self._check_events(events.get("application", {})))
        if findings:
            return {
                "root_cause": "System instability indicated by event log errors",
                "confidence": 0.7,
                "findings": findings,
                "resolutions": ["Run SFC scan", "Update drivers", "Review Event Viewer"],
            }
        return {"root_cause": "System stability normal", "confidence": 0.2, "findings": []}

    def _analyze_network_no_internet(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        net = snapshot.get("network", {})
        findings.extend(self._check_interfaces(net.get("interfaces", [])))
        findings.extend(self._check_connectivity(net.get("connectivity", {})))
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        return self._result_from_findings(findings,
            "Network adapter disabled, driver failure, or upstream connectivity loss",
            0.80, ["Reset network adapter", "Update network driver", "Restart router"])

    def _analyze_network_slow(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        findings.extend(self._check_cpu(snapshot.get("system", {}).get("cpu", {})))
        return self._result_from_findings(findings,
            "Bandwidth saturation from background processes or network congestion",
            0.70, ["Close bandwidth-heavy apps", "Test wired connection"])

    def _analyze_wifi_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = []
        interfaces = snapshot.get("network", {}).get("interfaces", [])
        wifi = [i for i in interfaces if "wi" in i.get("name", "").lower()]
        if wifi and not any(i.get("is_up") for i in wifi):
            findings.append({"title": "Wi-Fi adapter is down", "description": "",
                             "severity": "critical", "confidence": 0.85})
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        return self._result_from_findings(findings,
            "Wi-Fi driver problem, weak signal, or adapter power management", 0.75,
            ["Update Wi-Fi driver", "Forget and reconnect to network"])

    def _analyze_vpn_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_interfaces(snapshot.get("network", {}).get("interfaces", []))
        return self._result_from_findings(findings,
            "VPN client conflict or adapter binding issue", 0.70,
            ["Disconnect VPN", "Reset network stack", "Update VPN client"])

    def _analyze_defender_disabled(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_security(snapshot.get("software", {}).get("security", {}))
        return self._result_from_findings(findings,
            "Windows Defender or real-time protection disabled", 0.90,
            ["Enable Windows Defender", "Enable real-time protection"])

    def _analyze_firewall_disabled(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_firewall(snapshot.get("software", {}).get("firewall", {}))
        return self._result_from_findings(findings,
            "Windows Firewall disabled on one or more profiles", 0.90,
            ["Enable Windows Firewall for all profiles"])

    def _analyze_malware_suspected(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_security(snapshot.get("software", {}).get("security", {}))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        return self._result_from_findings(findings,
            "Potential malware — security disabled or suspicious process activity", 0.80,
            ["Run Windows Defender full scan", "Check startup programs"])

    def _analyze_suspicious_activity(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_security(snapshot.get("software", {}).get("security", {}))
        findings.extend(self._check_startup(snapshot.get("system", {}).get("startup", [])))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "Unusual processes, startup entries, or security anomalies", 0.75,
            ["Review startup programs", "Run security scan"])

    def _analyze_high_cpu(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_cpu(snapshot.get("system", {}).get("cpu", {}))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        return self._result_from_findings(findings,
            "Processes consuming excessive CPU resources", 0.85,
            ["End CPU-heavy processes", "Check for malware", "Disable startup items"])

    def _analyze_high_memory(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_memory(snapshot.get("system", {}).get("memory", {}))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        return self._result_from_findings(findings,
            "Insufficient RAM or memory leak in applications", 0.80,
            ["Close memory-intensive apps", "Increase page file", "Consider RAM upgrade"])

    def _analyze_slow_boot(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_startup(snapshot.get("system", {}).get("startup", []))
        findings.extend(self._check_services(snapshot.get("system", {}).get("services", {})))
        findings.extend(self._check_disks(snapshot.get("hardware", {}).get("disks", [])))
        return self._result_from_findings(findings,
            "Excessive startup programs or slow storage delaying boot", 0.80,
            ["Disable unnecessary startup programs", "Upgrade to SSD"])

    def _analyze_bsod(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("system", {}))
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        findings.extend(self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {})))
        return self._result_from_findings(findings,
            "Driver conflict, hardware failure, or corrupted system files", 0.75,
            ["Update drivers", "Run SFC and DISM", "Check minidump files"])

    def _analyze_windows_update(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_updates(snapshot.get("software", {}).get("windows_update", {}))
        findings.extend(self._check_disks(snapshot.get("hardware", {}).get("disks", [])))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "Corrupted update cache or stopped Windows Update services", 0.80,
            ["Reset Windows Update", "Free disk space", "Run DISM"])

    def _analyze_boot_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_disks(snapshot.get("hardware", {}).get("disks", []))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        findings.extend(self._check_services(snapshot.get("system", {}).get("services", {})))
        return self._result_from_findings(findings,
            "Corrupted boot configuration or failing storage device", 0.70,
            ["Boot to Safe Mode", "Run chkdsk", "Run SFC from recovery"])

    def _analyze_activation(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("system", {}))
        return self._result_from_findings(findings,
            "License validation failure or hardware change affecting activation", 0.65,
            ["Run Activation troubleshooter", "Verify genuine Windows"])

    def _analyze_drive_failure(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_disks(snapshot.get("hardware", {}).get("disks", []))
        findings.extend(self._check_smart(snapshot.get("hardware", {}).get("smart", [])))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "Failing storage device or critically low disk space", 0.85,
            ["Back up data immediately", "Run chkdsk", "Check SMART status"])

    def _analyze_ram_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_memory(snapshot.get("system", {}).get("memory", {}))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "Insufficient RAM or faulty memory module", 0.75,
            ["Run Windows Memory Diagnostic", "Reseat RAM modules"])

    def _analyze_gpu_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        wmi = snapshot.get("hardware", {}).get("wmi_hardware", {})
        if not wmi.get("gpus"):
            findings.append({"title": "No GPU detected", "description": "",
                             "severity": "warning", "confidence": 0.7})
        return self._result_from_findings(findings,
            "GPU driver issue or hardware failure", 0.75,
            ["Update graphics driver", "Reinstall GPU driver cleanly"])

    def _analyze_usb_issues(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "USB controller driver issue or power management", 0.70,
            ["Try different USB port", "Update USB controller drivers"])

    def _analyze_thermal(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {}))
        findings.extend(self._check_cpu(snapshot.get("system", {}).get("cpu", {})))
        return self._result_from_findings(findings,
            "CPU/GPU temperatures exceeding safe operating limits", 0.85,
            ["Clean cooling system", "Ensure adequate ventilation"])

    def _analyze_thermal_throttling(self, snapshot: dict, evidence: dict) -> dict:
        return self._analyze_thermal(snapshot, evidence)

    def _analyze_fan_noise(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {}))
        findings.extend(self._check_cpu(snapshot.get("system", {}).get("cpu", {})))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        return self._result_from_findings(findings,
            "Fans at maximum speed due to high temperatures or CPU load", 0.75,
            ["Clean dust from fans", "Check for runaway processes"])

    def _analyze_gaming_fps(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_cpu(snapshot.get("system", {}).get("cpu", {}))
        findings.extend(self._check_memory(snapshot.get("system", {}).get("memory", {})))
        findings.extend(self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {})))
        return self._result_from_findings(findings,
            "GPU bottleneck, thermal throttling, or insufficient resources", 0.75,
            ["Update GPU drivers", "Lower graphics settings", "Enable Game Mode"])

    def _analyze_gaming_stutter(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_cpu(snapshot.get("system", {}).get("cpu", {}))
        findings.extend(self._check_disks(snapshot.get("hardware", {}).get("disks", [])))
        findings.extend(self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {})))
        return self._result_from_findings(findings,
            "CPU spikes, disk I/O stutter, or thermal throttling", 0.70,
            ["Move game to SSD", "Disable fullscreen optimizations"])

    def _analyze_gaming_crashes(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("application", {}))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "GPU driver crash or corrupted game files", 0.75,
            ["Verify game files", "Update GPU drivers", "Disable overlays"])

    def _analyze_input_lag(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_cpu(snapshot.get("system", {}).get("cpu", {}))
        findings.extend(self._check_connectivity(snapshot.get("network", {}).get("connectivity", {})))
        return self._result_from_findings(findings,
            "High CPU usage or network latency adding input delay", 0.65,
            ["Disable V-Sync", "Use wired peripherals", "Close background apps"])

    def _analyze_shader_errors(self, snapshot: dict, evidence: dict) -> dict:
        return self._analyze_gpu_issues(snapshot, evidence)

    def _analyze_audio(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        findings.extend(self._check_services(snapshot.get("system", {}).get("services", {})))
        return self._result_from_findings(findings,
            "Audio driver problem or disabled audio service", 0.80,
            ["Set correct default device", "Update audio driver", "Restart audio service"])

    def _analyze_audio_crackling(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_cpu(snapshot.get("system", {}).get("cpu", {}))
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        return self._result_from_findings(findings,
            "Audio buffer underrun or driver sample rate mismatch", 0.75,
            ["Update audio driver", "Disable audio enhancements"])

    def _analyze_microphone(self, snapshot: dict, evidence: dict) -> dict:
        return self._analyze_audio(snapshot, evidence)

    def _analyze_display(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        wmi = snapshot.get("hardware", {}).get("wmi_hardware", {})
        if not wmi.get("gpus"):
            findings.append({"title": "No display adapter detected", "description": "",
                             "severity": "warning", "confidence": 0.7})
        return self._result_from_findings(findings,
            "GPU driver issue or display connection problem", 0.75,
            ["Update graphics driver", "Check cable connections", "Press Win+P"])

    def _analyze_printer(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_services(snapshot.get("system", {}).get("services", {}))
        return self._result_from_findings(findings,
            "Print spooler stopped or printer driver issue", 0.80,
            ["Restart print spooler", "Re-add printer", "Update driver"])

    def _analyze_webcam(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        findings.extend(self._check_security(snapshot.get("software", {}).get("security", {})))
        return self._result_from_findings(findings,
            "Camera driver issue or privacy settings blocking access", 0.80,
            ["Check camera privacy settings", "Update camera driver"])

    def _analyze_bluetooth(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_drivers(snapshot.get("hardware", {}).get("drivers", []))
        findings.extend(self._check_services(snapshot.get("system", {}).get("services", {})))
        return self._result_from_findings(findings,
            "Bluetooth service stopped or driver outdated", 0.75,
            ["Restart Bluetooth service", "Update Bluetooth driver", "Re-pair device"])

    def _analyze_browser_slow(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_dns(snapshot.get("network", {}).get("dns", {}))
        findings.extend(self._check_memory(snapshot.get("system", {}).get("memory", {})))
        findings.extend(self._check_connectivity(snapshot.get("network", {}).get("connectivity", {})))
        return self._result_from_findings(findings,
            "DNS issues, extensions, or high memory usage slowing browser", 0.75,
            ["Clear browser cache", "Disable extensions", "Flush DNS"])

    def _analyze_browser_crashes(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("application", {}))
        findings.extend(self._check_memory(snapshot.get("system", {}).get("memory", {})))
        return self._result_from_findings(findings,
            "Corrupted browser profile or extension conflict", 0.75,
            ["Update browser", "Disable extensions", "Reset browser settings"])

    def _analyze_browser_extensions(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_memory(snapshot.get("system", {}).get("memory", {}))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        return self._result_from_findings(findings,
            "Problematic extension causing crashes or slowness", 0.80,
            ["Disable extensions one at a time", "Remove suspicious extensions"])

    def _analyze_browser_cache(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_disks(snapshot.get("hardware", {}).get("disks", []))
        return self._result_from_findings(findings,
            "Corrupted browser cache or cookies", 0.85,
            ["Clear cache and cookies", "Reset browser settings"])

    def _analyze_app_crashes(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("application", {}))
        findings.extend(self._check_memory(snapshot.get("system", {}).get("memory", {})))
        return self._result_from_findings(findings,
            "Application bug, missing dependency, or compatibility issue", 0.75,
            ["Update application", "Reinstall", "Install VC++ redistributables"])

    def _analyze_wont_install(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_disks(snapshot.get("hardware", {}).get("disks", []))
        findings.extend(self._check_events(snapshot.get("events", {}).get("application", {})))
        return self._result_from_findings(findings,
            "Insufficient disk space or installer service issue", 0.80,
            ["Free disk space", "Run installer as admin", "Clear temp folder"])

    def _analyze_licensing(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_connectivity(snapshot.get("network", {}).get("connectivity", {}))
        return self._result_from_findings(findings,
            "License validation failure or activation server unreachable", 0.70,
            ["Verify system date/time", "Check internet", "Re-enter license key"])

    def _analyze_compatibility(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("application", {}))
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        return self._result_from_findings(findings,
            "Application incompatible with OS or missing runtime", 0.75,
            ["Run in compatibility mode", "Install required .NET/runtime"])

    def _analyze_battery_drain(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_battery(snapshot.get("hardware", {}).get("battery"))
        findings.extend(self._check_processes(snapshot.get("system", {}).get("processes", [])))
        findings.extend(self._check_cpu(snapshot.get("system", {}).get("cpu", {})))
        return self._result_from_findings(findings,
            "Background processes or degraded battery causing fast drain", 0.75,
            ["Run powercfg /batteryreport", "Enable battery saver", "Close background apps"])

    def _analyze_battery_not_charging(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_battery(snapshot.get("hardware", {}).get("battery"))
        findings.extend(self._check_drivers(snapshot.get("hardware", {}).get("drivers", [])))
        return self._result_from_findings(findings,
            "Faulty charger, degraded battery, or power driver issue", 0.70,
            ["Try different charger", "Update battery/ACPI drivers"])

    def _analyze_battery_health(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_battery(snapshot.get("hardware", {}).get("battery"))
        return self._result_from_findings(findings,
            "Battery capacity significantly degraded", 0.80,
            ["Run powercfg /batteryreport", "Consider battery replacement"])

    def _analyze_general_investigation(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._gather_all_findings(snapshot)
        if findings:
            top = findings[0].get("title", "Issue detected")
            return {"root_cause": f"Investigation found: {top}",
                    "confidence": 0.65, "findings": findings,
                    "resolutions": ["Address highest-severity findings first", "Generate full report"]}
        return {"root_cause": "No significant issues detected",
                "confidence": 0.3, "findings": [], "resolutions": ["System appears healthy"]}

    def _analyze_recent_changes(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_updates(snapshot.get("software", {}).get("windows_update", {}))
        findings.extend(self._check_startup(snapshot.get("system", {}).get("startup", [])))
        findings.extend(self._check_events(snapshot.get("events", {}).get("system", {})))
        return self._result_from_findings(findings,
            "Recent update or software change causing instability", 0.70,
            ["Roll back recent driver/update", "Uninstall recent software"])

    def _analyze_intermittent(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._check_events(snapshot.get("events", {}).get("system", {}))
        findings.extend(self._check_temperatures(snapshot.get("hardware", {}).get("temperatures", {})))
        findings.extend(self._check_cpu(snapshot.get("system", {}).get("cpu", {})))
        return self._result_from_findings(findings,
            "Intermittent failures from thermal, driver, or hardware issues", 0.55,
            ["Monitor Event Viewer", "Check temperatures under load", "Update drivers"])

    def _analyze_generic(self, snapshot: dict, evidence: dict) -> dict:
        findings = self._gather_all_findings(snapshot)
        if findings:
            return {"root_cause": findings[0].get("title", "Issue detected"),
                    "confidence": findings[0].get("confidence", 0.5),
                    "findings": findings, "resolutions": ["Review findings and take action"]}
        return {"root_cause": "Analysis complete — no issues found",
                "confidence": 0.2, "findings": [], "resolutions": []}
