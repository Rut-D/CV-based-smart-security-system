
import sys
import json
from pathlib import Path

from PySide6.QtCore import QUrl, QObject, Slot
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebChannel import QWebChannel


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from operator_app.backend.watchlist_manager import (
    add_record,
    get_records,
    update_record,
    delete_record
)

from operator_app.backend.auth import register_user, login_user

FRONTEND_PATH = PROJECT_ROOT / "operator_app" / "frontend"
HTML_FILE = FRONTEND_PATH / "index.html"



class AuthBridge(QObject):

    # User Registration
    @Slot(str, str, str, str, result=str)
    def registerUser(self, full_name, email, user_id, password):
        result = register_user(
            full_name, email, user_id, password
        )
        return json.dumps(result)

    # User Login
    @Slot(str, str, result=str)
    def loginUser(self, user_id, password):
        result = login_user(user_id, password)
        return json.dumps(result)

    # Get all Watchlist Records
    @Slot(result=str)
    def getWatchlist(self):
        records = get_records()

        for record in records:
            record["id"] = f"W{record['watchlist_id']:03d}"

        return json.dumps(records)

    # Add Watchlist Record
    @Slot(str, str, str, result=str)
    def addWatchlistRecord(self, name, image_path, description):
        result = add_record(name, image_path, description)

        if result["success"]:
            result["id"] = f"W{result['record_id']:03d}"

        return json.dumps(result)

    # Update Watchlist Record
    @Slot(str, str, str, str, result=bool)
    def updateWatchlistRecord(self, record_id, name, image_path, description):
        try:
            numeric_id = int(record_id.replace("W", ""))
            return update_record(
                numeric_id, name, image_path, description
            )
        except ValueError:
            return False

    # Delete Watchlist Record
    @Slot(str, result=bool)
    def deleteWatchlistRecord(self, record_id):
        try:
            numeric_id = int(record_id.replace("W", ""))
            return delete_record(numeric_id)
        except ValueError:
            return False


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
