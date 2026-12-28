
import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_PATH = PROJECT_ROOT / "operator_app" / "frontend"
HTML_FILE = FRONTEND_PATH / "index.html"


class SecurityApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("CV Based Smart Security System")
        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)

        self.browser = QWebEngineView()
        self.setCentralWidget(self.browser)

        if not HTML_FILE.exists():
            QMessageBox.critical(
                self,
                "Frontend Error",
                f"Could not find frontend file:\n{HTML_FILE}"
            )
            sys.exit(1)

        self.browser.load(QUrl.fromLocalFile(str(HTML_FILE)))


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = SecurityApp()
    window.show()

    sys.exit(app.exec())
