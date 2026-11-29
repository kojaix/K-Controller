import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from PySide6.QtCore import QCoreApplication, QTimer

from backend.device_manager import DeviceManager


app = QCoreApplication(sys.argv)
manager = DeviceManager()


def show_event(event):
    if event["type"] == "button":
        state = "PRESSIONADO" if event["value"] else "SOLTO"
        print(f'{event["player"]} | {event["name"]}: {state}')

    elif event["type"] == "axis":
        print(f'{event["player"]} | {event["name"]}: {event["value"]}')


manager.event_manager.controller_updated.connect(show_event)


def finish():
    print("\nEncerrando leitores...")
    manager.stop_reading()
    print("Teste finalizado.")
    app.quit()


print("Iniciando os controles...")
manager.start_reading()

timer = QTimer()
timer.setSingleShot(True)
timer.timeout.connect(finish)
timer.start(20000)

print("\nTeste iniciado por 20 segundos.")
print("Movimente os dois joysticks.\n")

app.exec()
