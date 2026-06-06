"""Seed knowledge base with troubleshooting articles."""

from __future__ import annotations

from rootcause.database.session import get_session
from rootcause.database.models import KnowledgeArticle
from rootcause.database.repositories import KnowledgeRepository


ARTICLES = [
    {
        "title": "No Internet Connection",
        "category": "Internet and Networking",
        "subcategory": "Connectivity",
        "symptoms": "Cannot browse websites, network icon shows disconnected or limited connectivity",
        "common_causes": "Disabled network adapter, faulty cable, router issues, driver problems, IP configuration errors",
        "resolution_steps": "1. Check physical connections\n2. Restart router/modem\n3. Run network troubleshooter\n4. Reset network stack (netsh winsock reset)\n5. Update network driver\n6. Flush DNS cache",
        "tags": ["network", "internet", "connectivity"],
        "related_issues": ["DNS resolution failure", "Slow internet"],
    },
    {
        "title": "DNS Resolution Failure",
        "category": "Internet and Networking",
        "subcategory": "DNS",
        "symptoms": "Some websites fail to load, 'DNS server not responding' errors, IP works but domains don't",
        "common_causes": "Corrupted DNS cache, misconfigured DNS servers, ISP DNS outage, firewall blocking DNS",
        "resolution_steps": "1. Flush DNS (ipconfig /flushdns)\n2. Change DNS to 8.8.8.8 / 1.1.1.1\n3. Restart DNS Client service\n4. Reset network adapter",
        "tags": ["dns", "network"],
        "related_issues": ["No Internet Connection"],
    },
    {
        "title": "Blue Screen of Death (BSOD)",
        "category": "Windows Problems",
        "subcategory": "Crashes",
        "symptoms": "System crashes to blue screen with stop code, automatic restart, data loss",
        "common_causes": "Faulty drivers, hardware failure, corrupted system files, incompatible software, overheating",
        "resolution_steps": "1. Note the stop code\n2. Check minidump in C:\\Windows\\Minidump\n3. Update all drivers\n4. Run SFC and DISM\n5. Check RAM with Windows Memory Diagnostic\n6. Monitor temperatures",
        "tags": ["bsod", "crash", "windows"],
        "related_issues": ["System instability", "Driver issues"],
    },
    {
        "title": "Windows Update Fails",
        "category": "Windows Problems",
        "subcategory": "Updates",
        "symptoms": "Updates stuck downloading/installing, error codes 0x800*, repeated failed attempts",
        "common_causes": "Corrupted update cache, stopped services, insufficient disk space, corrupted system files",
        "resolution_steps": "1. Free disk space\n2. Run Windows Update troubleshooter\n3. Reset Windows Update services\n4. Clear SoftwareDistribution folder\n5. Run DISM and SFC",
        "tags": ["windows update", "updates"],
        "related_issues": ["Low disk space", "System file corruption"],
    },
    {
        "title": "High CPU Usage",
        "category": "Performance Problems",
        "subcategory": "CPU",
        "symptoms": "System sluggish, fan running constantly, Task Manager shows high CPU, programs unresponsive",
        "common_causes": "Background processes, malware, Windows Update, indexing service, browser tabs, driver issues",
        "resolution_steps": "1. Identify process in Task Manager\n2. End unnecessary tasks\n3. Disable startup programs\n4. Run malware scan\n5. Update drivers\n6. Check for Windows Updates",
        "tags": ["cpu", "performance", "slow"],
        "related_issues": ["High memory usage", "System slowness"],
    },
    {
        "title": "High Memory Usage",
        "category": "Performance Problems",
        "subcategory": "Memory",
        "symptoms": "Low available RAM, excessive page file usage, programs crashing, system freezing",
        "common_causes": "Too many open applications, memory leaks, insufficient RAM, Superfetch/SysMain",
        "resolution_steps": "1. Close unused programs\n2. Check for memory leaks in browsers\n3. Increase page file size\n4. Disable unnecessary startup items\n5. Consider RAM upgrade",
        "tags": ["memory", "ram", "performance"],
        "related_issues": ["High CPU usage", "System slowness"],
    },
    {
        "title": "Low Disk Space",
        "category": "Performance Problems",
        "subcategory": "Storage",
        "symptoms": "Disk space warnings, programs fail to save, Windows Update fails, system slowdown",
        "common_causes": "Large temp files, old Windows updates, full recycle bin, large downloads, hibernation file",
        "resolution_steps": "1. Run Disk Cleanup\n2. Remove temp files\n3. Uninstall unused programs\n4. Move files to external storage\n5. Disable hibernation if not needed",
        "tags": ["disk", "storage", "space"],
        "related_issues": ["Slow disk performance"],
    },
    {
        "title": "No Audio Output",
        "category": "Audio Problems",
        "subcategory": "No Sound",
        "symptoms": "No sound from speakers/headphones, red X on volume icon, apps show audio playing but no output",
        "common_causes": "Wrong default device, disabled audio service, driver issues, muted output, hardware failure",
        "resolution_steps": "1. Check volume and mute settings\n2. Set correct default playback device\n3. Restart Windows Audio service\n4. Update audio driver\n5. Run audio troubleshooter",
        "tags": ["audio", "sound", "speakers"],
        "related_issues": ["Audio crackling"],
    },
    {
        "title": "Display Not Detected",
        "category": "Display Problems",
        "subcategory": "Monitor",
        "symptoms": "External monitor not detected, black screen, wrong resolution, flickering display",
        "common_causes": "Loose cable, outdated graphics driver, wrong display mode, faulty cable/monitor",
        "resolution_steps": "1. Check cable connections\n2. Press Win+P to change display mode\n3. Update graphics driver\n4. Try different cable/port\n5. Roll back recent driver update",
        "tags": ["display", "monitor", "gpu"],
        "related_issues": ["Graphics driver issues"],
    },
    {
        "title": "Windows Defender Disabled",
        "category": "Security Problems",
        "subcategory": "Antivirus",
        "symptoms": "Security warning in Action Center, Defender shows as off, third-party AV conflict",
        "common_causes": "Third-party antivirus, group policy, malware disabling protection, corrupted Defender",
        "resolution_steps": "1. Open Windows Security\n2. Enable real-time protection\n3. Remove conflicting third-party AV\n4. Run Defender offline scan\n5. Check group policy settings",
        "tags": ["security", "defender", "antivirus"],
        "related_issues": ["Firewall disabled"],
    },
    {
        "title": "Overheating",
        "category": "Thermal Problems",
        "subcategory": "Temperature",
        "symptoms": "Loud fans, system shutdowns, performance throttling, hot to touch",
        "common_causes": "Dust buildup, dried thermal paste, failing fan, blocked vents, high ambient temperature",
        "resolution_steps": "1. Clean dust from vents and fans\n2. Ensure proper ventilation\n3. Check fan operation in BIOS\n4. Replace thermal paste if experienced\n5. Use cooling pad for laptops",
        "tags": ["thermal", "overheating", "temperature"],
        "related_issues": ["Performance throttling", "Unexpected shutdowns"],
    },
    {
        "title": "Battery Draining Fast",
        "category": "Battery Problems",
        "subcategory": "Power",
        "symptoms": "Battery depletes quickly, doesn't hold charge, sudden shutdown on battery",
        "common_causes": "Aging battery, background processes, high brightness, failing battery cells, power-hungry apps",
        "resolution_steps": "1. Check battery health report (powercfg /batteryreport)\n2. Reduce screen brightness\n3. Enable battery saver mode\n4. Close background apps\n5. Consider battery replacement",
        "tags": ["battery", "power", "laptop"],
        "related_issues": ["High CPU usage"],
    },
    {
        "title": "Game Stuttering / Low FPS",
        "category": "Gaming Problems",
        "subcategory": "Performance",
        "symptoms": "Low frame rates, stuttering, input lag, crashes during gaming",
        "common_causes": "Outdated GPU drivers, background processes, thermal throttling, insufficient RAM/VRAM, fullscreen optimizations",
        "resolution_steps": "1. Update GPU drivers\n2. Close background apps\n3. Lower in-game settings\n4. Disable fullscreen optimizations\n5. Monitor GPU temperatures\n6. Enable Game Mode",
        "tags": ["gaming", "fps", "gpu"],
        "related_issues": ["Overheating", "High CPU usage"],
    },
    {
        "title": "USB Device Not Recognized",
        "category": "Peripheral Problems",
        "subcategory": "USB",
        "symptoms": "USB device not detected, 'device not recognized' error, intermittent connection",
        "common_causes": "Faulty USB port, driver issues, power management settings, damaged cable/device",
        "resolution_steps": "1. Try different USB port\n2. Update USB controller drivers\n3. Disable USB selective suspend\n4. Uninstall device and reconnect\n5. Check Device Manager for errors",
        "tags": ["usb", "peripheral", "device"],
        "related_issues": ["Driver issues"],
    },
    {
        "title": "Browser Running Slow",
        "category": "Browser Problems",
        "subcategory": "Performance",
        "symptoms": "Pages load slowly, browser freezes, high memory usage, frequent crashes",
        "common_causes": "Too many extensions, corrupted cache, outdated browser, malware, insufficient RAM",
        "resolution_steps": "1. Clear browser cache and cookies\n2. Disable unnecessary extensions\n3. Update browser\n4. Reset browser settings\n5. Check for malware",
        "tags": ["browser", "chrome", "edge", "firefox"],
        "related_issues": ["High memory usage"],
    },
]


def seed_knowledge_base() -> None:
    session = get_session()
    repo = KnowledgeRepository(session)
    if repo.count() > 0:
        return
    for article_data in ARTICLES:
        article = KnowledgeArticle(**article_data)
        repo.add(article)
