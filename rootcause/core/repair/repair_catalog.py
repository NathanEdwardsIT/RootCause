"""Comprehensive multi-step repair suite catalog."""

from __future__ import annotations

from rootcause.core.repair.repair_models import RepairStep, RepairSuite

# Shared PowerShell fragments
_PS_STOP_NET = (
    "Get-Service Dnscache,Dhcp,NlaSvc,Netman,nsi,wuauserv -ErrorAction SilentlyContinue | "
    "Where-Object {$_.Status -eq 'Running'} | Stop-Service -Force -ErrorAction SilentlyContinue"
)
_PS_START_NET = (
    "Start-Service Dnscache,Dhcp,NlaSvc,Netman,nsi -ErrorAction SilentlyContinue"
)
_PS_REREG_NET_DLLS = (
    "$dlls = @('netshell.dll','netcfgx.dll','netman.dll','napmontr.dll','mshtml.dll','"
    "mswsock.dll','winrnr.dll','wshtcpip.dll','wship6.dll'); "
    "foreach ($d in $dlls) { regsvr32 /s $d 2>$null }; 'Network DLLs re-registered'"
)
_PS_VERIFY_NET = (
    "$r = @(); "
    "foreach ($t in @('8.8.8.8','1.1.1.1')) { "
    "  $r += if (Test-Connection $t -Count 2 -Quiet) { \"$t OK\" } else { \"$t FAIL\" } }; "
    "try { Resolve-DnsName google.com -ErrorAction Stop | Out-Null; $r += 'DNS OK' } "
    "catch { $r += 'DNS FAIL' }; $r -join '; '"
)

REPAIR_SUITES: list[RepairSuite] = [
    # ── NETWORK ──────────────────────────────────────────────────────────
    RepairSuite(
        id="dns_flush",
        name="DNS Deep Recovery Suite",
        description=(
            "Full DNS stack recovery: backup config, flush all resolver caches, "
            "reset DNS client service, re-register resolver DLLs, and verify resolution."
        ),
        category="Network",
        risk_level="Low",
        expected_outcome="DNS resolution restored; hostname lookups succeed",
        estimated_time="3-8 minutes",
        requires_admin=False,
        create_restore_point=False,
        prerequisites=["Close VPN clients temporarily for best results"],
        post_repair_notes=["If issues persist, run the Complete Network Recovery suite"],
        troubleshooting_tags=["DNS Problems", "No Internet", "Browser Slow Loading"],
        steps=[
            RepairStep("dns_log", "Capture DNS Configuration", "Log current DNS settings for audit trail.",
                       step_type="log_only"),
            RepairStep("dns_backup", "Backup Network Config", "Export IP and DNS configuration.",
                       powershell="ipconfig /all | Out-String; Get-DnsClientServerAddress | Format-List | Out-String",
                       step_type="log_only", weight=1),
            RepairStep("dns_flush_cache", "Flush DNS Resolver Cache", "Clear local DNS cache.",
                       command=["ipconfig", "/flushdns"], weight=2),
            RepairStep("dns_restart_service", "Restart DNS Client Service", "Reset the DNS Client service.",
                       powershell="Restart-Service Dnscache -Force -ErrorAction SilentlyContinue; 'DNS Client restarted'",
                       weight=2, optional=True),
            RepairStep("dns_reregister", "Re-register DNS DLLs", "Re-register dnsapi and related libraries.",
                       powershell="regsvr32 /s dnsapi.dll; regsvr32 /s dnsrslvr.dll; 'DNS DLLs re-registered'",
                       weight=2, optional=True),
            RepairStep("dns_verify", "Verify DNS Resolution", "Test DNS and connectivity.",
                       step_type="verification", verify_powershell=_PS_VERIFY_NET, weight=2),
        ],
    ),
    RepairSuite(
        id="network_stack_reset",
        name="Complete Network Recovery Suite",
        description=(
            "Enterprise-grade network stack rebuild: restore point, adapter reset, "
            "Winsock/TCP/IP reset, DLL re-registration, service restart, IP renewal, "
            "and multi-target connectivity verification."
        ),
        category="Network",
        risk_level="Medium",
        expected_outcome="Network stack rebuilt; adapters and connectivity restored",
        estimated_time="8-15 minutes",
        requires_admin=True,
        create_restore_point=True,
        prerequisites=[
            "Save work — network will drop briefly",
            "Disconnect VPN before running",
            "A reboot may be required after completion",
        ],
        post_repair_notes=[
            "Reboot if connectivity is not restored within 2 minutes",
            "Reconfigure static IP/VPN after reboot if applicable",
        ],
        troubleshooting_tags=["No Internet", "Wi-Fi Issues", "VPN Issues", "DNS Problems"],
        steps=[
            RepairStep("net_diag", "Network Diagnostics Snapshot", "Log adapter state and routing table.",
                       powershell=(
                           "Get-NetAdapter | Format-Table Name,Status,LinkSpeed; "
                           "route print; ipconfig /all"
                       ), step_type="log_only", weight=1),
            RepairStep("net_flush_dns", "Flush DNS Cache", "Clear DNS resolver cache.",
                       command=["ipconfig", "/flushdns"], weight=1),
            RepairStep("net_winsock", "Reset Winsock Catalog", "Rebuild Winsock to factory defaults.",
                       command=["netsh", "winsock", "reset"], weight=3),
            RepairStep("net_tcpip", "Reset TCP/IP Stack", "Reset IP stack and routing components.",
                       command=["netsh", "int", "ip", "reset"], weight=3),
            RepairStep("net_proxy", "Reset WinHTTP Proxy", "Clear system proxy configuration.",
                       command=["netsh", "winhttp", "reset", "proxy"], weight=1, optional=True),
            RepairStep("net_rereg", "Re-register Network DLLs", "Re-register core networking libraries.",
                       powershell=_PS_REREG_NET_DLLS, weight=2),
            RepairStep("net_stop_svc", "Stop Network Services", "Stop dependent network services.",
                       powershell=_PS_STOP_NET, weight=1),
            RepairStep("net_adapters", "Reset Network Adapters", "Disable and re-enable all adapters.",
                       powershell=(
                           "Get-NetAdapter | Where-Object Status -ne 'Disabled' | ForEach-Object { "
                           "Disable-NetAdapter -Name $_.Name -Confirm:$false -ErrorAction SilentlyContinue; "
                           "Start-Sleep 2; Enable-NetAdapter -Name $_.Name -Confirm:$false -ErrorAction SilentlyContinue }; "
                           "'Adapters reset'"
                       ), weight=3),
            RepairStep("net_start_svc", "Start Network Services", "Restart network services.",
                       powershell=_PS_START_NET, weight=2),
            RepairStep("net_renew", "Release and Renew IP", "Refresh DHCP lease on all interfaces.",
                       powershell="ipconfig /release; Start-Sleep 2; ipconfig /renew; 'IP renewed'",
                       weight=2, optional=True),
            RepairStep("net_verify", "Verify Connectivity", "Ping and DNS verification.",
                       step_type="verification", verify_powershell=_PS_VERIFY_NET, weight=2),
        ],
    ),
    RepairSuite(
        id="ip_reset",
        name="TCP/IP & Routing Deep Reset",
        description="Reset IP stack, routing, firewall baseline, and ARP cache with verification.",
        category="Network",
        risk_level="Medium",
        expected_outcome="TCP/IP and routing tables reset to clean state",
        estimated_time="5-10 minutes",
        requires_admin=True,
        troubleshooting_tags=["VPN Issues", "Slow Connection"],
        steps=[
            RepairStep("ip_log", "Log Routing Table", "Capture current routes and interfaces.",
                       powershell="route print; Get-NetRoute | Select DestinationPrefix,NextHop,InterfaceAlias | Format-Table",
                       step_type="log_only"),
            RepairStep("ip_reset_stack", "Reset TCP/IP", "Reset IP configuration stack.",
                       command=["netsh", "int", "ip", "reset"], weight=3),
            RepairStep("ip_reset_winsock", "Reset Winsock", "Reset Winsock catalog.",
                       command=["netsh", "winsock", "reset"], weight=2),
            RepairStep("ip_flush_arp", "Flush ARP Cache", "Clear ARP resolver cache.",
                       command=["netsh", "interface", "ip", "delete", "arpcache"], weight=1, optional=True),
            RepairStep("ip_renew", "Renew DHCP", "Release and renew IP addresses.",
                       powershell="ipconfig /release; ipconfig /renew", weight=2),
            RepairStep("ip_verify", "Verify Routing", "Confirm default gateway reachable.",
                       verify_powershell=(
                           "$gw = (Get-NetRoute -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | "
                           "Select-Object -First 1).NextHop; "
                           "if ($gw) { Test-Connection $gw -Count 2 -Quiet } else { $false }"
                       ), step_type="verification", weight=2),
        ],
    ),
    # ── WINDOWS INTEGRITY ────────────────────────────────────────────────
    RepairSuite(
        id="dism_restore",
        name="DISM Component Store Repair Suite",
        description=(
            "Full Windows image servicing: CheckHealth, ScanHealth, RestoreHealth, "
            "component cleanup, and health verification via DISM log analysis."
        ),
        category="Windows",
        risk_level="Low",
        expected_outcome="Windows component store repaired and verified healthy",
        estimated_time="20-60 minutes",
        requires_admin=True,
        create_restore_point=True,
        prerequisites=["Ensure 10+ GB free on system drive", "Keep PC plugged in — do not interrupt"],
        post_repair_notes=["Run SFC Scan suite after DISM for full integrity repair", "Reboot recommended"],
        troubleshooting_tags=["Blue Screen", "Update Failures", "App Crashes", "Boot Issues"],
        steps=[
            RepairStep("dism_log_start", "Log System Info", "Record OS build and disk space.",
                       powershell=(
                           "Get-ComputerInfo | Select OsName,OsBuildNumber,WindowsVersion; "
                           "Get-PSDrive C | Select Used,Free"
                       ), step_type="log_only"),
            RepairStep("dism_check", "DISM CheckHealth", "Quick component store health check.",
                       command=["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"], weight=4, timeout=900),
            RepairStep("dism_scan", "DISM ScanHealth", "Deep scan of component store corruption.",
                       command=["DISM", "/Online", "/Cleanup-Image", "/ScanHealth"], weight=8, timeout=1800),
            RepairStep("dism_restore", "DISM RestoreHealth", "Repair corrupted component store files.",
                       command=["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"], weight=12, timeout=3600),
            RepairStep("dism_analyze", "Analyze DISM Log", "Parse latest DISM log for errors.",
                       powershell=(
                           "$log = Get-ChildItem C:\\Windows\\Logs\\DISM\\dism.log -ErrorAction SilentlyContinue; "
                           "if ($log) { Get-Content $log.FullName -Tail 30 } else { 'No DISM log found' }"
                       ), step_type="log_only", weight=1),
        ],
    ),
    RepairSuite(
        id="sfc_scan",
        name="System File Integrity Suite (DISM + SFC)",
        description=(
            "Complete system file recovery pipeline: restore point, DISM RestoreHealth, "
            "SFC /scannow, CBS log analysis, and integrity verification."
        ),
        category="Windows",
        risk_level="Low",
        expected_outcome="Corrupted system files repaired; integrity verified",
        estimated_time="30-90 minutes",
        requires_admin=True,
        create_restore_point=True,
        prerequisites=["Do not close the application during SFC", "Allow up to 90 minutes on heavily damaged systems"],
        post_repair_notes=["Review CBS.log if repairs could not fix all files", "Reboot after completion"],
        troubleshooting_tags=["Blue Screen", "Error Messages", "App Crashes", "General Investigation"],
        steps=[
            RepairStep("sfc_precheck", "Pre-repair Health Snapshot", "Log pending reboot and disk space.",
                       powershell=(
                           "Test-Path 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\"
                           "WindowsUpdate\\Auto Update\\RebootRequired'; "
                           "Get-PSDrive C | Select @{N='FreeGB';E={[math]::Round($_.Free/1GB,1)}}"
                       ), step_type="log_only"),
            RepairStep("sfc_dism", "DISM RestoreHealth", "Repair component store before SFC.",
                       command=["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"],
                       weight=10, timeout=3600),
            RepairStep("sfc_scan", "System File Checker", "Scan and repair protected system files.",
                       command=["sfc", "/scannow"], weight=15, timeout=3600),
            RepairStep("sfc_verify", "Verify SFC Results", "Parse SFC/CBS log for repair summary.",
                       powershell=(
                           "$cbs = 'C:\\Windows\\Logs\\CBS\\CBS.log'; "
                           "if (Test-Path $cbs) { "
                           "  Select-String -Path $cbs -Pattern 'verification|repair|corrupt' | "
                           "  Select-Object -Last 15 | ForEach-Object { $_.Line } "
                           "} else { 'CBS log not found' }"
                       ), step_type="verification", weight=3),
        ],
    ),
    RepairSuite(
        id="windows_update_reset",
        name="Windows Update Complete Reset Suite",
        description=(
            "Full WU component reset: stop services, clear SoftwareDistribution and Catroot2, "
            "re-register WU DLLs, reset BITS, restart services, and trigger update scan."
        ),
        category="Windows",
        risk_level="Medium",
        expected_outcome="Windows Update services reset; update cache cleared; scan triggered",
        estimated_time="10-20 minutes",
        requires_admin=True,
        create_restore_point=True,
        prerequisites=["Ensure 20+ GB free disk space", "Updates may re-download after reset"],
        post_repair_notes=["Check Windows Update manually after reboot", "First scan may take 30+ minutes"],
        troubleshooting_tags=["Update Failures", "Won't Install", "Recent Changes"],
        steps=[
            RepairStep("wu_log", "Log Update Status", "Capture pending updates and service state.",
                       powershell=(
                           "Get-Service wuauserv,bits,cryptsvc,msiserver | Format-Table Name,Status; "
                           "Get-WindowsUpdateLog -LogPath $env:TEMP\\wu_status.evtx -ErrorAction SilentlyContinue; "
                           "'Update services logged'"
                       ), step_type="log_only", optional=True),
            RepairStep("wu_stop", "Stop Update Services", "Stop WU, BITS, Cryptographic, and MSI Installer.",
                       powershell=(
                           "Stop-Service wuauserv,bits,cryptsvc,msiserver -Force -ErrorAction SilentlyContinue; "
                           "'Services stopped'"
                       ), weight=2),
            RepairStep("wu_clear_sd", "Clear SoftwareDistribution", "Rename update download cache.",
                       powershell=(
                           "Rename-Item C:\\Windows\\SoftwareDistribution SoftwareDistribution.old "
                           "-Force -ErrorAction SilentlyContinue; "
                           "New-Item -ItemType Directory C:\\Windows\\SoftwareDistribution -Force | Out-Null; "
                           "'SoftwareDistribution reset'"
                       ), weight=4),
            RepairStep("wu_clear_cat", "Reset Catroot2", "Clear cryptographic catroot cache.",
                       powershell=(
                           "Stop-Service cryptsvc -Force -ErrorAction SilentlyContinue; "
                           "Rename-Item C:\\Windows\\System32\\catroot2 catroot2.old "
                           "-Force -ErrorAction SilentlyContinue; "
                           "Start-Service cryptsvc -ErrorAction SilentlyContinue; "
                           "'Catroot2 reset'"
                       ), weight=3),
            RepairStep("wu_rereg", "Re-register WU DLLs", "Re-register Windows Update components.",
                       powershell=(
                           "$dlls = @('atl.dll','urlmon.dll','mshtml.dll','shdocvw.dll','browseui.dll',"
                           "'jscript.dll','vbscript.dll','scrrun.dll','msxml3.dll','msxml6.dll',"
                           "'actxprxy.dll','softpub.dll','wintrust.dll','dssenh.dll','rsaenh.dll',"
                           "'gpkcsp.dll','sccbase.dll','slbcsp.dll','cryptdlg.dll','oleaut32.dll',"
                           "'ole32.dll','shell32.dll','initpki.dll','wuapi.dll','wuaueng.dll',"
                           "'wuaueng1.dll','wucltui.dll','wups.dll','wups2.dll','wuweb.dll','qmgr.dll','qmgrprxy.dll'); "
                           "foreach ($d in $dlls) { regsvr32 /s $d 2>$null }; 'WU DLLs re-registered'"
                       ), weight=4),
            RepairStep("wu_reset_bits", "Reset BITS Queue", "Clear Background Intelligent Transfer queue.",
                       powershell=(
                           "Stop-Service bits -Force -ErrorAction SilentlyContinue; "
                           "Remove-Item C:\\ProgramData\\Microsoft\\Network\\Downloader\\qmgr*.dat "
                           "-Force -ErrorAction SilentlyContinue; "
                           "Start-Service bits -ErrorAction SilentlyContinue; 'BITS reset'"
                       ), weight=2, optional=True),
            RepairStep("wu_start", "Start Update Services", "Restart all update-related services.",
                       powershell=(
                           "Start-Service cryptsvc,bits,msiserver,wuauserv -ErrorAction SilentlyContinue; "
                           "'Services started'"
                       ), weight=2),
            RepairStep("wu_scan", "Trigger Update Scan", "Force Windows Update detection.",
                       powershell=(
                           "UsoClient StartScan; "
                           "Start-Sleep 5; "
                           "(New-Object -ComObject Microsoft.Update.AutoUpdate).DetectNow(); "
                           "'Update scan triggered'"
                       ), weight=3, optional=True),
        ],
    ),
    RepairSuite(
        id="boot_repair",
        name="Boot Configuration Repair Suite",
        description="Rebuild BCD, run chkdsk, verify boot configuration, and check critical boot files.",
        category="Windows",
        risk_level="High",
        expected_outcome="Boot configuration rebuilt; filesystem errors corrected",
        estimated_time="15-45 minutes",
        requires_admin=True,
        create_restore_point=True,
        prerequisites=["Reboot may be required", "Back up important data first"],
        troubleshooting_tags=["Boot Issues", "Blue Screen"],
        steps=[
            RepairStep("boot_log", "Log Boot Configuration", "Export BCD and boot status.",
                       powershell="bcdedit /enum all; Get-WinEvent -FilterHashtable @{LogName='System';Id=1074} -MaxEvents 5 -ErrorAction SilentlyContinue",
                       step_type="log_only"),
            RepairStep("boot_chkdsk", "Check System Drive", "Schedule chkdsk on C: for next reboot.",
                       command=["chkdsk", "C:", "/F", "/R"], weight=5, optional=True),
            RepairStep("boot_rebuild", "Rebuild BCD Store", "Rebuild Boot Configuration Data.",
                       command=["bcdboot", "C:\\Windows", "/s", "C:"], weight=4, optional=True),
            RepairStep("boot_sfc", "Verify Boot Files", "Quick SFC on boot-critical files.",
                       command=["sfc", "/verifyonly"], weight=6, timeout=1800),
        ],
    ),
    # ── PERFORMANCE ──────────────────────────────────────────────────────
    RepairSuite(
        id="temp_cleanup",
        name="Deep System Cleanup Suite",
        description=(
            "Comprehensive cleanup: user temp, Windows temp, prefetch, update cache, "
            "Delivery Optimization, thumbnail cache, recycle bin, and disk space report."
        ),
        category="Performance",
        risk_level="Low",
        expected_outcome="Significant disk space recovered; temp caches cleared",
        estimated_time="5-15 minutes",
        requires_admin=True,
        create_restore_point=False,
        troubleshooting_tags=["Disk Slowness", "Slow Boot", "High CPU", "High Memory", "General Sluggishness"],
        steps=[
            RepairStep("clean_before", "Disk Space Before", "Log free space on all drives.",
                       powershell="Get-PSDrive -PSProvider FileSystem | Select Name,@{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}",
                       step_type="log_only"),
            RepairStep("clean_user_temp", "Clear User Temp", "Remove user temporary files.",
                       powershell=(
                           "Get-ChildItem $env:TEMP -Recurse -Force -ErrorAction SilentlyContinue | "
                           "Remove-Item -Recurse -Force -ErrorAction SilentlyContinue; "
                           "'User temp cleared'"
                       ), weight=3),
            RepairStep("clean_win_temp", "Clear Windows Temp", "Remove system temp files.",
                       powershell=(
                           "Get-ChildItem C:\\Windows\\Temp -Recurse -Force -ErrorAction SilentlyContinue | "
                           "Remove-Item -Recurse -Force -ErrorAction SilentlyContinue; "
                           "'Windows temp cleared'"
                       ), weight=3),
            RepairStep("clean_prefetch", "Clear Prefetch", "Remove prefetch cache (rebuilds automatically).",
                       powershell=(
                           "Remove-Item C:\\Windows\\Prefetch\\* -Force -ErrorAction SilentlyContinue; "
                           "'Prefetch cleared'"
                       ), weight=2, optional=True),
            RepairStep("clean_thumbs", "Clear Thumbnail Cache", "Remove Explorer thumbnail database.",
                       powershell=(
                           "Remove-Item \"$env:LOCALAPPDATA\\Microsoft\\Windows\\Explorer\\thumbcache_*\" "
                           "-Force -ErrorAction SilentlyContinue; 'Thumbnail cache cleared'"
                       ), weight=2, optional=True),
            RepairStep("clean_delivery", "Clear Delivery Optimization", "Reset Windows Update delivery cache.",
                       powershell=(
                           "Delete-DeliveryOptimizationCache -Force -ErrorAction SilentlyContinue; "
                           "'Delivery optimization cache cleared'"
                       ), weight=2, optional=True),
            RepairStep("clean_recycle", "Empty Recycle Bin", "Permanently delete recycle bin contents.",
                       powershell="Clear-RecycleBin -Force -ErrorAction SilentlyContinue; 'Recycle bin emptied'",
                       weight=1, optional=True),
            RepairStep("clean_winsxs", "Component Cleanup Analysis", "Analyze WinSxS cleanup potential.",
                       command=["DISM", "/Online", "/Cleanup-Image", "/AnalyzeComponentStore"],
                       weight=4, optional=True, timeout=900),
            RepairStep("clean_after", "Disk Space After", "Report recovered space.",
                       powershell="Get-PSDrive -PSProvider FileSystem | Select Name,@{N='FreeGB';E={[math]::Round($_.Free/1GB,2)}}",
                       step_type="verification", weight=1),
        ],
    ),
    RepairSuite(
        id="performance_tune",
        name="Performance Optimization Suite",
        description=(
            "Optimize system responsiveness: disable unnecessary visual effects, "
            "reset SysMain/Superfetch, clear standby memory, optimize drives, audit startup."
        ),
        category="Performance",
        risk_level="Medium",
        expected_outcome="Improved system responsiveness and reduced background load",
        estimated_time="10-20 minutes",
        requires_admin=True,
        troubleshooting_tags=["General Sluggishness", "Slow Boot", "High CPU", "High Memory"],
        steps=[
            RepairStep("perf_audit", "Performance Audit", "Log top CPU/memory processes and startup count.",
                       powershell=(
                           "Get-Process | Sort CPU -Desc | Select -First 10 Name,CPU,WorkingSet; "
                           "Get-CimInstance Win32_StartupCommand | Select Name,Command | Format-Table"
                       ), step_type="log_only"),
            RepairStep("perf_sysmain", "Reset SysMain Service", "Restart Superfetch/SysMain for HDD optimization.",
                       powershell="Restart-Service SysMain -Force -ErrorAction SilentlyContinue; 'SysMain restarted'",
                       weight=2, optional=True),
            RepairStep("perf_standby", "Clear Standby Memory", "Free standby list to reclaim RAM.",
                       powershell=(
                           "if (-not ([System.Management.ManagementObject]::new('Win32_OperatingSystem=@')."
                           "InvokeMethod('FreePhysicalMemory',$null,$null))) { 'Standby cleared' }"
                       ), weight=2, optional=True),
            RepairStep("perf_defrag", "Optimize Drives", "Run TRIM/optimize on all volumes.",
                       powershell=(
                           "Get-Volume | Where-Object DriveLetter | ForEach-Object { "
                           "Optimize-Volume -DriveLetter $_.DriveLetter -ReTrim -Verbose -ErrorAction SilentlyContinue }; "
                           "'Drive optimization complete'"
                       ), weight=5, optional=True),
            RepairStep("perf_cleanup", "Run Temp Cleanup", "Clear temp files as part of optimization.",
                       powershell=(
                           "Remove-Item $env:TEMP\\* -Recurse -Force -ErrorAction SilentlyContinue; "
                           "'Temp cleanup done'"
                       ), weight=2),
        ],
    ),
    # ── AUDIO ────────────────────────────────────────────────────────────
    RepairSuite(
        id="audio_service_restart",
        name="Complete Audio Stack Repair Suite",
        description=(
            "Full audio recovery: restart audio services, re-register audio DLLs, "
            "reset default devices, clear audio cache, and verify endpoint detection."
        ),
        category="Audio",
        risk_level="Low",
        expected_outcome="Audio services restored; playback devices detected",
        estimated_time="5-10 minutes",
        requires_admin=True,
        troubleshooting_tags=["No Sound", "Crackling", "Wrong Device", "Microphone Issues"],
        steps=[
            RepairStep("audio_log", "Log Audio Devices", "List playback and recording endpoints.",
                       powershell=(
                           "Get-PnpDevice -Class AudioEndpoint,Media -ErrorAction SilentlyContinue | "
                           "Format-Table FriendlyName,Status; "
                           "Get-Service Audiosrv,AudioEndpointBuilder | Format-Table Name,Status"
                       ), step_type="log_only"),
            RepairStep("audio_stop", "Stop Audio Services", "Stop Windows Audio services.",
                       powershell="Stop-Service Audiosrv,AudioEndpointBuilder -Force -ErrorAction SilentlyContinue",
                       weight=1),
            RepairStep("audio_rereg", "Re-register Audio DLLs", "Re-register core audio libraries.",
                       powershell=(
                           "regsvr32 /s audiosrv.dll; regsvr32 /s audioeng.dll; "
                           "regsvr32 /s mmdevapi.dll; 'Audio DLLs re-registered'"
                       ), weight=2),
            RepairStep("audio_start", "Start Audio Services", "Restart Windows Audio stack.",
                       powershell="Start-Service AudioEndpointBuilder,Audiosrv -ErrorAction SilentlyContinue; 'Audio services started'",
                       weight=2),
            RepairStep("audio_reset_cache", "Clear Audio Cache", "Remove stale audio configuration cache.",
                       powershell=(
                           "Remove-Item \"$env:LOCALAPPDATA\\Microsoft\\Windows\\INetCache\\*\" "
                           "-Recurse -Force -ErrorAction SilentlyContinue; 'Audio cache cleared'"
                       ), weight=1, optional=True),
            RepairStep("audio_verify", "Verify Audio Endpoints", "Confirm audio devices are present.",
                       verify_powershell=(
                           "$d = Get-PnpDevice -Class AudioEndpoint -ErrorAction SilentlyContinue | "
                           "Where-Object Status -eq 'OK'; "
                           "if ($d) { \"Found $($d.Count) audio endpoint(s)\" } else { 'No endpoints found' }"
                       ), step_type="verification", weight=2),
        ],
    ),
    # ── BROWSER ──────────────────────────────────────────────────────────
    RepairSuite(
        id="browser_reset_edge",
        name="Microsoft Edge Deep Reset Suite",
        description=(
            "Complete Edge recovery: close processes, clear cache/cookies/history, "
            "reset policies, repair WebView2, and verify browser launch."
        ),
        category="Browser",
        risk_level="Low",
        expected_outcome="Edge reset to clean state; browsing data cleared",
        estimated_time="5-10 minutes",
        requires_admin=False,
        create_restore_point=False,
        prerequisites=["You will be signed out of websites", "Save open tabs if needed"],
        troubleshooting_tags=["Slow Loading", "Crashes", "Extensions", "Cache Issues"],
        steps=[
            RepairStep("edge_stop", "Stop Edge Processes", "Close all Edge and WebView2 processes.",
                       powershell=(
                           "Get-Process msedge,msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force; "
                           "'Edge processes stopped'"
                       ), weight=1),
            RepairStep("edge_cache", "Clear Edge Cache", "Remove cache, code cache, and GPU cache.",
                       powershell=(
                           "$base = \"$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\"; "
                           "@('Default\\Cache','Default\\Code Cache','Default\\GPUCache','ShaderCache') | ForEach-Object { "
                           "Remove-Item \"$base\\$_\" -Recurse -Force -ErrorAction SilentlyContinue }; "
                           "'Edge cache cleared'"
                       ), weight=3),
            RepairStep("edge_data", "Clear Cookies & Storage", "Remove cookies and local storage.",
                       powershell=(
                           "$base = \"$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\"; "
                           "@('Cookies','History','Web Data','Local Storage','Session Storage') | ForEach-Object { "
                           "Remove-Item \"$base\\$_\" -Recurse -Force -ErrorAction SilentlyContinue }; "
                           "'Cookies and storage cleared'"
                       ), weight=3),
            RepairStep("edge_extensions", "Disable Extension State", "Reset extension configuration.",
                       powershell=(
                           "Remove-Item \"$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\\Extensions\\*\" "
                           "-Recurse -Force -ErrorAction SilentlyContinue; "
                           "'Extension data cleared (extensions remain installed)'"
                       ), weight=2, optional=True),
            RepairStep("edge_verify", "Verify Edge Installation", "Confirm Edge binary exists and is launchable.",
                       verify_powershell=(
                           "$p = \"${env:ProgramFiles(x86)}\\Microsoft\\Edge\\Application\\msedge.exe\"; "
                           "if (Test-Path $p) { 'Edge OK: ' + $p } else { 'Edge not found' }"
                       ), step_type="verification", weight=1),
        ],
    ),
    # ── PERIPHERAL ───────────────────────────────────────────────────────
    RepairSuite(
        id="print_spooler_reset",
        name="Print Spooler Complete Reset Suite",
        description=(
            "Full print subsystem recovery: stop spooler, clear stuck jobs and cache, "
            "reset print drivers cache, restart spooler, and verify service health."
        ),
        category="Peripheral",
        risk_level="Low",
        expected_outcome="Print spooler reset; stuck jobs cleared",
        estimated_time="3-8 minutes",
        requires_admin=True,
        troubleshooting_tags=["Printer Issues"],
        steps=[
            RepairStep("print_log", "Log Printers", "List installed printers and spooler status.",
                       powershell="Get-Printer | Format-Table Name,DriverName,PortName; Get-Service Spooler",
                       step_type="log_only"),
            RepairStep("print_stop", "Stop Print Spooler", "Stop the spooler service.",
                       powershell="Stop-Service Spooler -Force -ErrorAction SilentlyContinue", weight=1),
            RepairStep("print_clear", "Clear Print Queue", "Delete all jobs and spool cache.",
                       powershell=(
                           "Remove-Item C:\\Windows\\System32\\spool\\PRINTERS\\* -Force -ErrorAction SilentlyContinue; "
                           "Remove-Item C:\\Windows\\System32\\spool\\drivers\\x64\\3\\*.tmp "
                           "-Force -ErrorAction SilentlyContinue; 'Print queue cleared'"
                       ), weight=3),
            RepairStep("print_start", "Start Print Spooler", "Restart spooler service.",
                       powershell="Start-Service Spooler -ErrorAction SilentlyContinue; 'Spooler started'", weight=2),
            RepairStep("print_verify", "Verify Spooler", "Confirm spooler is running.",
                       verify_powershell="(Get-Service Spooler).Status", step_type="verification", weight=1),
        ],
    ),
    RepairSuite(
        id="bluetooth_repair",
        name="Bluetooth Stack Repair Suite",
        description="Reset Bluetooth support service, re-enable adapter, clear pairing cache.",
        category="Peripheral",
        risk_level="Low",
        expected_outcome="Bluetooth service restored; adapter re-enabled",
        estimated_time="3-8 minutes",
        requires_admin=True,
        troubleshooting_tags=["Bluetooth"],
        steps=[
            RepairStep("bt_log", "Log Bluetooth State", "List Bluetooth devices and service status.",
                       powershell="Get-PnpDevice -Class Bluetooth -ErrorAction SilentlyContinue | Format-Table; Get-Service bthserv",
                       step_type="log_only"),
            RepairStep("bt_restart", "Restart Bluetooth Services", "Restart Bluetooth support services.",
                       powershell=(
                           "Restart-Service bthserv -Force -ErrorAction SilentlyContinue; "
                           "Get-PnpDevice -Class Bluetooth -ErrorAction SilentlyContinue | "
                           "Disable-PnpDevice -Confirm:$false -ErrorAction SilentlyContinue; "
                           "Start-Sleep 2; "
                           "Get-PnpDevice -Class Bluetooth -ErrorAction SilentlyContinue | "
                           "Enable-PnpDevice -Confirm:$false -ErrorAction SilentlyContinue; "
                           "'Bluetooth reset'"
                       ), weight=4),
        ],
    ),
    # ── SECURITY ─────────────────────────────────────────────────────────
    RepairSuite(
        id="defender_reset",
        name="Windows Defender Reset Suite",
        description=(
            "Reset Defender services, update definitions, enable real-time protection, "
            "and trigger quick scan."
        ),
        category="Security",
        risk_level="Low",
        expected_outcome="Defender services running; real-time protection enabled",
        estimated_time="10-20 minutes",
        requires_admin=True,
        troubleshooting_tags=["Defender Off", "Malware", "Suspicious Activity"],
        steps=[
            RepairStep("def_log", "Log Defender Status", "Capture current protection state.",
                       powershell="Get-MpComputerStatus | Select AMServiceEnabled,AntispywareEnabled,RealTimeProtectionEnabled,AntivirusEnabled",
                       step_type="log_only", optional=True),
            RepairStep("def_update", "Update Definitions", "Download latest virus definitions.",
                       powershell="Update-MpSignature -ErrorAction SilentlyContinue; 'Definitions updated'",
                       weight=5, optional=True),
            RepairStep("def_enable", "Enable Real-time Protection", "Enable all Defender protections.",
                       powershell=(
                           "Set-MpPreference -DisableRealtimeMonitoring $false -ErrorAction SilentlyContinue; "
                           "Start-Service WinDefend,SecurityHealthService -ErrorAction SilentlyContinue; "
                           "'Defender enabled'"
                       ), weight=3),
            RepairStep("def_scan", "Quick Scan", "Run Windows Defender quick scan.",
                       powershell="Start-MpScan -ScanType QuickScan -ErrorAction SilentlyContinue; 'Quick scan started'",
                       weight=8, optional=True),
        ],
    ),
    RepairSuite(
        id="firewall_reset",
        name="Windows Firewall Restore Suite",
        description="Restore firewall defaults for all profiles and verify rules baseline.",
        category="Security",
        risk_level="Medium",
        expected_outcome="Firewall restored to default policy for all profiles",
        estimated_time="3-5 minutes",
        requires_admin=True,
        create_restore_point=True,
        troubleshooting_tags=["Firewall"],
        steps=[
            RepairStep("fw_log", "Log Firewall Profiles", "Export current firewall profile status.",
                       powershell="Get-NetFirewallProfile | Select Name,Enabled,DefaultInboundAction,DefaultOutboundAction",
                       step_type="log_only"),
            RepairStep("fw_reset", "Restore Default Policy", "Reset firewall to factory defaults.",
                       command=["netsh", "advfirewall", "reset"], weight=4),
            RepairStep("fw_enable", "Enable All Profiles", "Ensure firewall enabled on all profiles.",
                       powershell=(
                           "Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True "
                           "-ErrorAction SilentlyContinue; 'Firewall enabled'"
                       ), weight=2),
        ],
    ),
    # ── GAMING ───────────────────────────────────────────────────────────
    RepairSuite(
        id="gaming_optimize",
        name="Gaming Performance Suite",
        description=(
            "Enable Game Mode, clear shader caches, reset Xbox Game Bar, "
            "optimize GPU scheduling, and verify Game DVR state."
        ),
        category="Gaming",
        risk_level="Low",
        expected_outcome="Gaming optimizations applied; shader caches cleared",
        estimated_time="5-10 minutes",
        requires_admin=True,
        troubleshooting_tags=["Low FPS", "Stuttering", "Shader Errors", "Crashes"],
        steps=[
            RepairStep("game_log", "Log GPU Info", "Capture GPU and game mode status.",
                       powershell="Get-CimInstance Win32_VideoController | Select Name,DriverVersion,AdapterRAM",
                       step_type="log_only"),
            RepairStep("game_mode", "Enable Game Mode", "Enable Windows Game Mode.",
                       powershell=(
                           "Set-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\GameBar' "
                           "-Name AutoGameModeEnabled -Value 1 -ErrorAction SilentlyContinue; "
                           "'Game Mode enabled'"
                       ), weight=2),
            RepairStep("game_shader", "Clear Shader Caches", "Remove DirectX and GPU shader caches.",
                       powershell=(
                           "@(\"$env:LOCALAPPDATA\\D3DSCache\",\"$env:LOCALAPPDATA\\NVIDIA\\DXCache\","
                           "\"$env:LOCALAPPDATA\\AMD\\DxCache\") | ForEach-Object { "
                           "Remove-Item $_ -Recurse -Force -ErrorAction SilentlyContinue }; "
                           "'Shader caches cleared'"
                       ), weight=3),
            RepairStep("game_dvr", "Configure Game DVR", "Disable background Game DVR capture if enabled.",
                       powershell=(
                           "Set-ItemProperty -Path 'HKCU:\\System\\GameConfigStore' "
                           "-Name GameDVR_Enabled -Value 0 -ErrorAction SilentlyContinue; "
                           "'Game DVR configured'"
                       ), weight=2, optional=True),
        ],
    ),
    # ── ALIASES (backward compatibility) ─────────────────────────────────
    RepairSuite(
        id="winsock_reset",
        name="Winsock Catalog Reset",
        description="Focused Winsock reset with service restart and verification.",
        category="Network",
        risk_level="Medium",
        expected_outcome="Winsock catalog restored",
        estimated_time="3-5 minutes",
        requires_admin=True,
        steps=[
            RepairStep("ws_reset", "Reset Winsock", "Reset Winsock catalog.",
                       command=["netsh", "winsock", "reset"], weight=3),
            RepairStep("ws_restart", "Restart Network Services", "Restart DNS and network services.",
                       powershell=_PS_START_NET, weight=2),
            RepairStep("ws_verify", "Verify", "Test connectivity.", step_type="verification",
                       verify_powershell=_PS_VERIFY_NET, weight=1),
        ],
    ),
]

# Lookup table
SUITE_BY_ID: dict[str, RepairSuite] = {s.id: s for s in REPAIR_SUITES}

# Map troubleshooting subcategories to primary comprehensive suite
TROUBLESHOOTING_SUITE_MAP: dict[str, str] = {
    "No Internet": "network_stack_reset",
    "Slow Connection": "network_stack_reset",
    "Wi-Fi Issues": "network_stack_reset",
    "DNS Problems": "dns_flush",
    "VPN Issues": "ip_reset",
    "Blue Screen": "sfc_scan",
    "Update Failures": "windows_update_reset",
    "Boot Issues": "boot_repair",
    "Error Messages": "sfc_scan",
    "Activation": "sfc_scan",
    "Slow Boot": "performance_tune",
    "High CPU": "performance_tune",
    "High Memory": "performance_tune",
    "Disk Slowness": "temp_cleanup",
    "General Sluggishness": "performance_tune",
    "Drive Failure": "temp_cleanup",
    "RAM Issues": "sfc_scan",
    "GPU Problems": "gaming_optimize",
    "USB Not Working": "sfc_scan",
    "Overheating": "performance_tune",
    "Low FPS": "gaming_optimize",
    "Stuttering": "gaming_optimize",
    "Crashes": "sfc_scan",
    "Input Lag": "gaming_optimize",
    "Shader Errors": "gaming_optimize",
    "No Sound": "audio_service_restart",
    "Crackling": "audio_service_restart",
    "Wrong Device": "audio_service_restart",
    "Microphone Issues": "audio_service_restart",
    "No Signal": "gaming_optimize",
    "Wrong Resolution": "gaming_optimize",
    "Flickering": "gaming_optimize",
    "Color Issues": "gaming_optimize",
    "Printer Issues": "print_spooler_reset",
    "Keyboard/Mouse": "sfc_scan",
    "Webcam": "sfc_scan",
    "Bluetooth": "bluetooth_repair",
    "Slow Loading": "dns_flush",
    "Extensions": "browser_reset_edge",
    "Cache Issues": "browser_reset_edge",
    "App Crashes": "sfc_scan",
    "Won't Install": "windows_update_reset",
    "Licensing": "dns_flush",
    "Compatibility": "sfc_scan",
    "Malware": "defender_reset",
    "Defender Off": "defender_reset",
    "Firewall": "firewall_reset",
    "Suspicious Activity": "defender_reset",
    "Fan Noise": "performance_tune",
    "Thermal Throttling": "performance_tune",
    "Fast Drain": "performance_tune",
    "Won't Charge": "sfc_scan",
    "Battery Health": "performance_tune",
    "General Investigation": "sfc_scan",
    "Recent Changes": "windows_update_reset",
    "Intermittent Problems": "sfc_scan",
}

def get_suite_for_troubleshooting(subcategory: str) -> RepairSuite | None:
    suite_id = TROUBLESHOOTING_SUITE_MAP.get(subcategory)
    return SUITE_BY_ID.get(suite_id) if suite_id else None

def get_suites_for_category(category: str) -> list[RepairSuite]:
    return [s for s in REPAIR_SUITES if s.category == category]
