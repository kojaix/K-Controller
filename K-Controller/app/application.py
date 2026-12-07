"""Main application entry – sets up Qt, backend and QML."""

from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtCore import QCoreApplication

from backend.device_manager import DeviceManager
from backend.profile_manager import ProfileManager
from app.controller_bridge import ControllerBridge
from app.settings import Settings


class Application:
    def __init__(self):
        QCoreApplication.setOrganizationName("K-Controller")
        QCoreApplication.setApplicationName("K-Controller")
        QCoreApplication.setApplicationVersion("1.1.0")

        self.app = QGuiApplication([])
        self.engine = QQmlApplicationEngine()

        self.settings = Settings()
        self.device_manager = DeviceManager()
        self.profile_manager = ProfileManager()

        self.controller_bridge = ControllerBridge(
            self.device_manager,
            self.profile_manager,
            self.settings,
        )

    def run(self) -> int:
        qml_file = Path(__file__).resolve().parent.parent / "ui" / "Main.qml"

        controllers = self.device_manager.list_controllers()

        ctx = self.engine.rootContext()
        ctx.setContextProperty("connectedControllerCount", len(controllers))
        ctx.setContextProperty(
            "connectedControllerNames",
            [d["name"] for d in controllers],
        )
        ctx.setContextProperty("controllerBridge", self.controller_bridge)
        ctx.setContextProperty("profileManager", self.profile_manager)
        ctx.setContextProperty("deviceManager", self.device_manager)
        ctx.setContextProperty("appSettings", self.settings)

        self.engine.load(str(qml_file))

        if not self.engine.rootObjects():
            print("[Application] Failed to load QML")
            return 1

        self.app.aboutToQuit.connect(self.controller_bridge.stop)
        self.controller_bridge.start()

        return self.app.exec()
