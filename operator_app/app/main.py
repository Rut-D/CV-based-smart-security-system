
import sys
import json
from pathlib import Path

from PySide6.QtCore import QUrl, QObject, Slot
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebChannel import QWebChannel

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from operator_app.backend.auth import register_user, login_user

FRONTEND_PATH = PROJECT_ROOT / "operator_app" / "frontend"
HTML_FILE = FRONTEND_PATH / "index.html"


class AuthBridge(QObject):

    @Slot(str, str, str, str, result=str)
    def registerUser(self, full_name, email, user_id, password):
        result = register_user(
            full_name, email, user_id, password
        )
        return json.dumps(result)

    @Slot(str, str, result=str)
    def loginUser(self, user_id, password):
        result = login_user(user_id, password)
        return json.dumps(result)


class SecurityApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("CV Based Smart Security System")
        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)

        self.browser = QWebEngineView()
        self.setCentralWidget(self.browser)

        # Set up communication between JavaScript and Python
        self.bridge = AuthBridge()
        self.channel = QWebChannel(self.browser.page())
        self.channel.registerObject("backend", self.bridge)
        self.browser.page().setWebChannel(self.channel)

        if not HTML_FILE.exists():
            QMessageBox.critical(
                self,
                "Frontend Error",
                f"Could not find frontend file:\n{HTML_FILE}"
            )
            sys.exit(1)

        self.browser.load(
            QUrl.fromLocalFile(str(HTML_FILE))
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = SecurityApp()
    window.show()

    sys.exit(app.exec())
