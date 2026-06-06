# RootCause

**Advanced PC Diagnostic and Troubleshooting Platform**

RootCause is a professional desktop application for Windows that diagnoses, analyzes, and guides users through resolving PC problems. Built for IT technicians, repair shops, and advanced users.

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue)
![PyQt6](https://img.shields.io/badge/UI-PyQt6-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

##Screenshots

<img width="1401" height="679" alt="image" src="https://github.com/user-attachments/assets/35fc4336-67ff-4548-98fc-e53bfbf0f4db" />
<img width="1425" height="796" alt="image" src="https://github.com/user-attachments/assets/a9b61724-3f5f-4f6a-9a20-4339a442187a" />
<img width="1387" height="743" alt="image" src="https://github.com/user-attachments/assets/70772414-e31f-41a3-8345-2243ea623977" />


## Features

- **Dashboard** — System overview with health score, metrics, and quick findings
- **Diagnostics** — Node-based troubleshooting workflows with confidence scoring
- **Troubleshooting Center** — Category-based guided issue resolution
- **System Health** — Weighted 0–100 health score across 7 domains
- **Hardware Analysis** — CPU, RAM, storage, GPU, temperatures, SMART data
- **Network Analysis** — Adapters, connectivity, DNS, routing
- **Event Log Analysis** — Critical events, warnings, repeated failures
- **Software Repair Center** — Guided repairs (SFC, DISM, DNS flush, network reset, etc.)
- **PDF Reports** — Professional diagnostic reports with ReportLab
- **Knowledge Base** — Searchable troubleshooting database with 15+ articles
- **Modern UI** — Dark mode, rounded cards, animated health gauge, sidebar navigation

## Quick Start

### Prerequisites

- Windows 10/11
- Python 3.12 or later
- Administrator privileges recommended for repair operations

### Installation

```bash
# Clone or navigate to the project directory
cd "IT Troubleshooting Project"

# Install dependencies
python -m pip install -r requirements.txt

# Launch the application
python run.py
```

### First Run

1. Launch RootCause — the dashboard opens with the sidebar navigation
2. Click **Run Full Scan** on the Dashboard to collect system data
3. Review your **System Health** score and findings
4. Use **Diagnostics** or **Troubleshooting Center** to investigate specific issues
5. Generate a **PDF Report** from the Reports section

## Project Structure

```
rootcause/
├── main.py              # Entry point
├── app.py               # Application orchestrator
├── config.py            # Configuration and constants
├── collectors/          # System data collection (CPU, RAM, network, events...)
├── core/
│   ├── engine/          # Node-based diagnostic workflow engine
│   ├── analysis/        # Health scoring, event analysis, evidence
│   └── repair/          # Software repair center
├── database/            # SQLAlchemy models, session, repositories
├── knowledge/           # Knowledge base and search
├── reports/             # PDF report generation
└── ui/
    ├── theme.py         # Dark mode theme
    ├── widgets/         # Cards, sidebar, health gauge, progress
    └── pages/           # All application pages
docs/
├── architecture.md
├── developer.md
└── user_guide.md
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.12+ |
| UI Framework | PyQt6 |
| Database | SQLAlchemy + SQLite |
| Reports | ReportLab |
| System Info | psutil, pywin32, WMI |
| Platform | Windows APIs |

## Documentation

- [Architecture Guide](docs/architecture.md) — System design and module overview
- [Developer Guide](docs/developer.md) — Contributing and extending RootCause
- [User Guide](docs/user_guide.md) — End-user documentation

## License

This project is provided as-is for diagnostic and troubleshooting purposes. Repair operations may require administrator privileges and should be used with appropriate caution.
