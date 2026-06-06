# RootCause Architecture

## Overview

RootCause follows a modular layered architecture separating concerns into distinct, testable modules. The application behaves as an orchestrated system where data flows from collection through analysis to user-facing diagnostics and repairs.

```
┌─────────────────────────────────────────────────────────┐
│                     UI Layer (PyQt6)                     │
│  Dashboard │ Diagnostics │ Health │ Repair │ Reports    │
├─────────────────────────────────────────────────────────┤
│                  Application Controller                  │
│                      (app.py)                            │
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│Collector │Diagnostic│ Analysis │  Repair  │  Reporting  │
│Orchestra │  Engine  │  Engine  │  Engine  │  Generator  │
├──────────┴──────────┴──────────┴──────────┴─────────────┤
│                   Database Layer                         │
│              SQLAlchemy + SQLite                         │
├─────────────────────────────────────────────────────────┤
│              Windows System APIs                         │
│         psutil │ pywin32 │ WMI │ subprocess              │
└─────────────────────────────────────────────────────────┘
```

## Core Modules

### 1. Collectors (`rootcause/collectors/`)

Responsible for gathering system evidence. Each collector inherits from `BaseCollector` and implements a `collect()` method with `safe_collect()` error handling.

| Collector | Data Gathered |
|-----------|--------------|
| `SystemCollector` | OS info, CPU, RAM, processes, services, startup |
| `HardwareCollector` | Disks, SMART, temperatures, drivers, battery, WMI |
| `NetworkCollector` | Interfaces, connectivity, DNS, routing |
| `SoftwareCollector` | Installed apps, Windows Update, security, firewall |
| `EventLogCollector` | System and Application event logs |

The `CollectionOrchestrator` runs all collectors sequentially with progress callbacks.

### 2. Diagnostic Engine (`rootcause/core/engine/`)

Implements a **node-based troubleshooting architecture**:

```
Question → Evidence → Analysis → Conclusion → Action
```

**Node Types:**
- `QUESTION` — Presents options to the user
- `EVIDENCE` — Collects system data for specified keys
- `ANALYSIS` — Runs analyzer functions on evidence
- `CONCLUSION` — Reports root cause with confidence score
- `ACTION` — Recommends repair operations

**Workflow Definition** contains a graph of `WorkflowNode` objects connected via `next_nodes` (conditional) and `default_next` (linear).

The `WorkflowExecutor` maintains state (path, answers, evidence, findings, confidence) as it traverses the graph.

### 3. Analysis Engine (`rootcause/core/analysis/`)

| Component | Purpose |
|-----------|---------|
| `HealthScorer` | Weighted 0–100 score across 7 categories |
| `EvidenceAnalyzer` | Extracts issues from snapshot data |
| `EventLogAnalyzer` | Patterns, repeated failures, recommendations |

**Health Score Weights:**
- Performance: 18%
- Storage: 15%
- Security: 18%
- Stability: 17%
- Updates: 12%
- Drivers: 10%
- Thermals: 10%

### 4. Repair Engine (`rootcause/core/repair/`)

Catalog of `RepairDefinition` objects with:
- Risk level (Low/Medium/High/Critical)
- Expected outcome
- Command or PowerShell script
- Admin requirement flag

All executions are logged to the `repair_actions` database table.

### 5. Database Layer (`rootcause/database/`)

**Models:**
- `DiagnosticSession` — Workflow execution records
- `Finding` — Individual diagnostic findings
- `SystemSnapshot` — Point-in-time system data
- `RepairAction` — Repair execution history
- `KnowledgeArticle` — Troubleshooting articles
- `Report` — Generated PDF report metadata

**Repositories** provide data access patterns for each model.

### 6. Knowledge Base (`rootcause/knowledge/`)

SQLite-backed searchable articles with:
- Issue descriptions, symptoms, causes
- Step-by-step resolutions
- Related issues and tags

Seeded on first run via `seed_knowledge_base()`.

### 7. Reporting (`rootcause/reports/`)

`PDFReportGenerator` creates professional reports including:
- Health score with breakdown
- System summary
- Detected issues with confidence
- Recommended fixes
- Actions performed

### 8. UI Layer (`rootcause/ui/`)

**Theme** — Dark mode palette inspired by Linear/Notion/Windows 11

**Widgets:**
- `Card` / `MetricCard` — Rounded container components
- `Sidebar` — Navigation with search
- `HealthGauge` — Animated circular score visualization
- `DiagnosticProgress` — Workflow step indicator

**Pages** — One page per application section, inheriting from `BasePage`

## Data Flow

### Full System Scan
```
User clicks "Run Full Scan"
  → CollectionOrchestrator.collect_all()
  → HealthScorer.calculate(snapshot)
  → DiagnosticEngine.run_quick_scan(snapshot)
  → UI updates dashboard widgets
```

### Guided Diagnostic
```
User selects category → workflow
  → DiagnosticEngine.start_workflow(id)
  → WorkflowExecutor traverses nodes
  → EvidenceAnalyzer collects/analyzes at each step
  → Findings persisted to database
  → Conclusion with confidence + resolutions displayed
```

### Repair Execution
```
User selects repair → clicks Execute
  → RepairEngine.execute(id)
  → subprocess runs command/PowerShell
  → Output logged to database
  → Results displayed in UI
```

## Extension Points

1. **New Collectors** — Subclass `BaseCollector`, register in `CollectionOrchestrator`
2. **New Workflows** — Add `WorkflowDefinition` in `nodes.py`, register in `WORKFLOW_REGISTRY`
3. **New Analyzers** — Add method to `EvidenceAnalyzer.analyze()` dispatch
4. **New Repairs** — Add `RepairDefinition` to `REPAIR_CATALOG`
5. **New Knowledge** — Add article dict to `ARTICLES` in `base_data.py`
6. **New UI Pages** — Subclass `BasePage`, register in `MainWindow`

## Design Principles

- **Modular** — No monolithic files; each module has a single responsibility
- **Evidence-based** — Diagnoses backed by collected system data
- **Confidence scoring** — Every finding includes a confidence weight
- **Safe execution** — Collectors and repairs fail gracefully with error logging
- **Commercial quality** — Professional UI, PDF reports, persistent storage
