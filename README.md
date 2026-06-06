# RootCause

Windows desktop app for PC diagnostics, guided troubleshooting, and software repairs.

##Screenshots

<img width="1401" height="679" alt="image" src="https://github.com/user-attachments/assets/35fc4336-67ff-4548-98fc-e53bfbf0f4db" />
<img width="1425" height="796" alt="image" src="https://github.com/user-attachments/assets/a9b61724-3f5f-4f6a-9a20-4339a442187a" />
<img width="1387" height="743" alt="image" src="https://github.com/user-attachments/assets/70772414-e31f-41a3-8345-2243ea623977" />


## Features

- **Dashboard** - System overview with health score and quick findings
- **Diagnostics** - Workflow-based troubleshooting with confidence scoring
- **System Health** - Weighted 0-100 score across 7 categories
- **Hardware / Network / Events** - Detailed analysis pages
- **Software Repair Center** - SFC, DISM, DNS flush, network reset, and more
- **History** - Scan history, before/after comparison, diagnostic session log
- **PDF Reports** - Exportable diagnostic reports
- **Knowledge Base** - Searchable troubleshooting articles

## Quick Start

### Prerequisites

- Windows 10/11
- Python 3.12+
- Administrator privileges recommended for repair operations (use `run_as_admin.bat`)

### Installation

```bash
cd "IT Troubleshooting Project"
python -m pip install -r requirements.txt
python run.py
```

### First Run

1. Launch RootCause from the Dashboard
2. Click **Run Full System Scan**
3. Review health score and findings
4. Use Diagnostics or Troubleshooting for specific issues
5. Generate a PDF report or export JSON from History

## Development

```bash
python -m pip install -r requirements-dev.txt
pytest
python scripts/build_exe.py   # requires: pip install pyinstaller
```

## Project Structure

```
rootcause/
├── collectors/     # System data collection
├── core/           # Diagnostic engine, analysis, repairs
├── database/       # SQLAlchemy models and repositories
├── knowledge/      # Knowledge base
├── reports/        # PDF generation
├── ui/             # PyQt6 interface
└── utils/          # Settings, admin checks
docs/               # Architecture, developer, and user guides
```

## Documentation

- [Architecture Guide](docs/architecture.md)
- [Developer Guide](docs/developer.md)
- [User Guide](docs/user_guide.md)

## Data Storage

All data is stored locally in `data/`:

- `data/rootcause.db` - Sessions, snapshots, knowledge base
- `data/reports/` - PDF reports
- `data/exports/` - JSON snapshot exports
- `data/logs/` - Application logs

No data is sent to external servers.
