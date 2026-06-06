# RootCause Developer Guide

## Development Setup

```bash
# Clone the repository
cd "IT Troubleshooting Project"

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
python -m pip install -r requirements.txt

# Run the application
python run.py
```

## Code Organization

### Adding a New Collector

1. Create a file in `rootcause/collectors/`:

```python
from rootcause.collectors.base import BaseCollector

class MyCollector(BaseCollector):
    name = "my_data"

    def collect(self) -> dict:
        return {"key": "value"}
```

2. Register in `rootcause/collectors/orchestrator.py`:

```python
from rootcause.collectors.my_module import MyCollector

self._collectors = [
    # ...existing collectors...
    MyCollector(),
]
```

### Adding a Diagnostic Workflow

1. Define nodes in `rootcause/core/engine/nodes.py`:

```python
def _build_my_workflow() -> WorkflowDefinition:
    nodes = {
        "start": WorkflowNode(
            id="start",
            node_type=NodeType.QUESTION,
            title="My Workflow",
            question="What is the issue?",
            options=[{"id": "a", "label": "Option A"}],
            next_nodes={"a": "conclusion"},
        ),
        "conclusion": WorkflowNode(
            id="conclusion",
            node_type=NodeType.CONCLUSION,
            title="Diagnosis",
            root_cause="Identified cause",
            confidence_weight=0.8,
            resolutions=["Fix step 1", "Fix step 2"],
        ),
    }
    return WorkflowDefinition(
        id="my_workflow",
        category="My Category",
        subcategory="My Subcategory",
        title="My Troubleshooter",
        description="Description",
        entry_node="start",
        nodes=nodes,
    )
```

2. Register in `_register_all()`:

```python
workflows = [
    # ...existing...
    _build_my_workflow(),
]
```

### Adding a Custom Analyzer

In `rootcause/core/analysis/evidence.py`:

```python
def _analyze_my_check(self, snapshot, evidence):
    findings = []
    # Analyze snapshot data
    return {
        "root_cause": "Cause description",
        "confidence": 0.75,
        "findings": findings,
        "resolutions": ["Step 1", "Step 2"],
    }
```

Register in the `analyze()` method's `analyzers` dict.

### Adding a Repair Operation

In `rootcause/core/repair/repair_engine.py`, add to `REPAIR_CATALOG`:

```python
RepairDefinition(
    id="my_repair",
    name="My Repair",
    description="What it does",
    category="Category",
    risk_level="Low",
    expected_outcome="What to expect",
    command=["cmd", "/arg"],  # or powershell="..."
    requires_admin=True,
)
```

### Adding a Knowledge Article

In `rootcause/knowledge/base_data.py`, add to `ARTICLES`:

```python
{
    "title": "Article Title",
    "category": "Category",
    "subcategory": "Subcategory",
    "symptoms": "What the user sees",
    "common_causes": "Why it happens",
    "resolution_steps": "1. Step one\n2. Step two",
    "tags": ["tag1"],
    "related_issues": ["Related Article"],
}
```

Delete `data/rootcause.db` to re-seed on next launch.

### Adding a UI Page

1. Create `rootcause/ui/pages/my_page.py`:

```python
from rootcause.ui.pages.base_page import BasePage

class MyPage(BasePage):
    def __init__(self, app_controller, parent=None):
        super().__init__(app_controller, parent)
        self.add_page_header("My Page", "Subtitle")
        # Add widgets to self._layout
```

2. Register in `rootcause/ui/main_window.py` and `rootcause/ui/widgets/sidebar.py`.

## Database

SQLite database at `data/rootcause.db`. Schema is auto-created on first run.

To inspect:
```bash
python -c "from rootcause.database.session import init_database; init_database(); print('OK')"
```

## Threading

Long-running operations use `QThread` workers:
- `CollectionWorker` — System data collection
- `RepairWorker` — Repair execution
- `ReportWorker` — PDF generation

Never block the UI thread with collectors or repairs.

## Testing

```bash
# Verify imports
python -c "from rootcause.app import RootCauseApp; print('Imports OK')"

# Test health scorer
python -c "
from rootcause.core.analysis.health_scorer import HealthScorer
scorer = HealthScorer()
result = scorer.calculate({'system': {'cpu': {'usage_percent': 50}, 'memory': {'used_percent': 60}}})
print(f'Score: {result[\"overall\"]}')
"

# Test knowledge base
python -c "
from rootcause.database.session import init_database
from rootcause.knowledge.base_data import seed_knowledge_base
from rootcause.knowledge.search import KnowledgeSearch
init_database()
seed_knowledge_base()
results = KnowledgeSearch().search('internet')
print(f'Found {len(results)} articles')
"
```

## Coding Standards

- Python 3.12+ with type hints
- `from __future__ import annotations` in all modules
- Logging via `logging.getLogger(__name__)`
- Subprocess calls use `CREATE_NO_WINDOW` flag on Windows
- UI colors from `rootcause.ui.theme.Colors`
- No hardcoded paths — use `rootcause.config` constants

## Architecture Decisions

| Decision | Rationale |
|----------|-----------|
| SQLite over PostgreSQL | Single-user desktop app, zero config |
| Node-based workflows | Flexible branching, reusable components |
| Repository pattern | Clean data access, testable |
| QThread workers | Responsive UI during long operations |
| Weighted health score | Actionable single metric with drill-down |
