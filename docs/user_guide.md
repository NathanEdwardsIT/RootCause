# RootCause User Guide

## Getting Started

RootCause is a desktop diagnostic tool that helps you identify, understand, and fix problems on your Windows PC. It combines automated system analysis with guided troubleshooting workflows.

### Launching the Application

```bash
python run.py
```

The application opens in dark mode with a sidebar on the left for navigation.

## Dashboard

The Dashboard provides an at-a-glance view of your system:

1. Click **Run Full Scan** to collect system data (takes 30–60 seconds)
2. View your **System Health Score** (0–100) in the animated gauge
3. Check metric cards for CPU, Memory, Disk, and Network status
4. Review **Recent Findings** for automatically detected issues

**Health Score Grades:**
| Score | Grade |
|-------|-------|
| 90–100 | Excellent |
| 75–89 | Good |
| 60–74 | Fair |
| 40–59 | Poor |
| 0–39 | Critical |

## Diagnostics

Guided troubleshooting with evidence-based analysis:

1. Select an **Issue Category** from the left panel (e.g., "Performance Problems")
2. Choose an available **Workflow** (e.g., "Performance Troubleshooter")
3. Answer questions about your symptoms
4. RootCause collects evidence and analyzes your system automatically
5. Review the **Root Cause** with confidence score and recommended resolutions

### How Confidence Scores Work

- **80–100%** — Strong evidence supports this diagnosis
- **60–79%** — Likely cause based on available evidence
- **Below 60%** — Possible cause, further investigation recommended

## Troubleshooting Center

A visual grid of all issue categories and subcategories. Click any subcategory to jump to the relevant diagnostic workflow or knowledge base article.

**Categories include:**
Internet & Networking, Windows Problems, Performance, Hardware, Gaming, Audio, Display, Peripherals, Browser, Software, Security, Thermal, Battery, and Unknown Issues.

## System Health

Detailed breakdown of your health score across seven domains:

- **Performance** — CPU, memory, startup programs
- **Storage** — Disk space usage
- **Security** — Windows Defender, firewall
- **Stability** — Event log errors
- **Updates** — Windows Update status
- **Drivers** — Driver health
- **Thermals** — Temperature readings

Click **Refresh Health Score** after making system changes.

## Hardware Analysis

View detailed hardware information:
- CPU, RAM, GPU specifications
- Storage devices with usage percentages
- Temperature sensors
- Battery status (laptops)
- BIOS version

## Network Analysis

- **Connectivity Status** — Ping tests to key targets
- **Network Interfaces** — Active adapters and IP addresses
- **DNS Configuration** — Configured DNS servers

## Event Log Analysis

Review Windows event logs with:
- Critical and error event listing
- Warning events
- Repeated failure detection (same error occurring 3+ times)
- Automated recommendations

## Software Repair Center

Execute guided repair operations:

| Repair | Risk | Description |
|--------|------|-------------|
| Flush DNS Cache | Low | Clears DNS resolver cache |
| Reset Network Stack | Medium | Resets Winsock catalog |
| SFC Scan | Low | Repairs corrupted system files |
| DISM Repair | Low | Repairs Windows component store |
| Reset Windows Update | Medium | Clears update cache |
| Clean Temp Files | Low | Frees disk space |
| Restart Audio Services | Low | Fixes audio issues |

**Before executing repairs:**
1. Review the risk level badge
2. Read the expected outcome
3. Note that some repairs require administrator privileges
4. SFC and DISM scans may take 15–45 minutes

## Reports

Generate professional PDF reports containing:
- System health score and breakdown
- System summary (hardware, OS)
- Detected issues with severity
- Recommended fixes
- Actions performed

Double-click any report in the history list to open it.

## Knowledge Base

Searchable database of troubleshooting articles:

1. Use the search bar to find issues by keyword
2. Browse articles in the left panel
3. View symptoms, common causes, and step-by-step resolutions

Articles cover common issues like BSOD, network problems, performance issues, audio problems, and more.

## Search Everywhere

Use the search bar in the sidebar to search across the knowledge base from any page. Press Enter to search.

## Settings

- **Auto-scan on startup** — Optionally run a system scan when the app launches
- **Notifications** — Toggle diagnostic notifications
- View data storage locations and application version

## Tips for Best Results

1. **Run as Administrator** for full repair capability
2. **Run a Full Scan first** before starting diagnostics
3. **Generate a Report** before and after repairs to track changes
4. **Check Event Logs** for recurring patterns
5. **Review Health Score breakdown** to prioritize fixes

## Troubleshooting RootCause

| Issue | Solution |
|-------|----------|
| App won't start | Verify Python 3.12+ and `pip install -r requirements.txt` |
| Scan fails | Run as Administrator |
| Repair fails | Check if admin privileges are needed |
| Missing data | Click "Run Full Scan" on Dashboard |
| Database issues | Delete `data/rootcause.db` and restart |

## Data Storage

All data is stored locally in the `data/` directory:
- `data/rootcause.db` — Diagnostic sessions, knowledge base, reports metadata
- `data/reports/` — Generated PDF reports
- `data/logs/` — Application logs

No data is sent to external servers.
