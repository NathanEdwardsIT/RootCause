"""RootCause application entry point."""

import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from rootcause.app import RootCauseApp
from rootcause.ui.theme import apply_theme


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("RootCause")
    app.setOrganizationName("RootCause")
    apply_theme(app)

    root_app = RootCauseApp()
    root_app.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
