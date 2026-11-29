from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from backend.device_manager import DeviceManager
from backend.profile_manager import ProfileManager

from app.controller_bridge import ControllerBridge


class Application:

    def __init__(self):
        self.app = QGuiApplication([])
        self.engine = QQmlApplicationEngine()

        self.device_manager = DeviceManager()
        self.profile_manager = ProfileManager()

        self.controller_bridge = ControllerBridge(
            self.device_manager,
            self.profile_manager
)

    def run(self):

        qml_file = (
            Path(__file__).resolve().parent.parent
            / "ui"
            / "Main.qml"
        )

        controllers = self.device_manager.list_controllers()

        self.engine.rootContext().setContextProperty(
            "connectedControllerCount",
            len(controllers)
        )

        self.engine.rootContext().setContextProperty(
            "connectedControllerNames",
            [device["name"] for device in controllers]
        )

        self.engine.rootContext().setContextProperty(
            "controllerBridge",
            self.controller_bridge
        )

        self.engine.rootContext().setContextProperty(
            "profileManager",
            self.profile_manager
        )

        self.engine.load(str(qml_file))

        if not self.engine.rootObjects():
            return 1

        self.app.aboutToQuit.connect(
            self.controller_bridge.stop
        )

        self.controller_bridge.start()

        return self.app.exec()
