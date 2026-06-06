"""Background QThread workers shared across pages."""

from __future__ import annotations

from PyQt6.QtCore import QThread, pyqtSignal


class RepairWorker(QThread):
    progress = pyqtSignal(dict)
    finished = pyqtSignal(dict)

    def __init__(
        self,
        repair_engine,
        repair_id: str,
        *,
        create_restore_point: bool | None = None,
    ) -> None:
        super().__init__()
        self.engine = repair_engine
        self.repair_id = repair_id
        self.create_restore_point = create_restore_point

    def run(self) -> None:
        self.engine.set_progress_callback(lambda p: self.progress.emit(p))
        result = self.engine.execute(
            self.repair_id,
            create_restore_point=self.create_restore_point,
        )
        self.engine.set_progress_callback(None)
        self.finished.emit(result)
