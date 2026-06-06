"""Confirmation dialogs for repair operations."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QDialogButtonBox, QLineEdit, QMessageBox,
)

from rootcause.core.repair.repair_engine import RepairDefinition
from rootcause.utils.admin import is_admin


def confirm_repair(parent, repair: RepairDefinition) -> bool:
    """Prompt the user before running a repair. Returns True if confirmed."""
    if repair.requires_admin and not is_admin():
        QMessageBox.warning(
            parent,
            "Administrator Required",
            f'"{repair.name}" requires administrator privileges.\n\n'
            "Restart RootCause using run_as_admin.bat or right-click and "
            '"Run as administrator".',
        )
        return False

    if repair.risk_level in ("Low",):
        return True

    if repair.risk_level in ("Medium",):
        reply = QMessageBox.question(
            parent,
            "Confirm Repair Suite",
            f"<b>{repair.name}</b> ({repair.risk_level} risk, {repair.step_count} steps)<br><br>"
            f"{repair.description}<br><br>"
            f"<b>Expected:</b> {repair.expected_outcome}<br><br>"
            "A system restore point will be created if enabled.<br>"
            "Proceed with this repair suite?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    # High / Critical — require typing the repair name
    dialog = _TypedConfirmDialog(parent, repair)
    return dialog.exec() == QDialog.DialogCode.Accepted


class _TypedConfirmDialog(QDialog):
    def __init__(self, parent, repair: RepairDefinition) -> None:
        super().__init__(parent)
        self.repair = repair
        self.setWindowTitle("Confirm High-Risk Repair")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(
            f'<b>{repair.name}</b> ({repair.risk_level} risk)<br><br>'
            f'{repair.description}<br><br>'
            f'<b>Expected:</b> {repair.expected_outcome}<br><br>'
            f'Type <b>{repair.name}</b> below to confirm:'
        ))

        self._input = QLineEdit()
        self._input.setPlaceholderText(repair.name)
        layout.addWidget(self._input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if self._input.text().strip().lower() == self.repair.name.lower():
            self.accept()
        else:
            QMessageBox.warning(self, "Mismatch", "Repair name did not match.")
