import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QCoreApplication, QTimer
from backend.input_reader import InputReader


app = QCoreApplication(sys.argv)

joystick1 = InputReader("/dev/input/event7", "Joystick 1")
joystick2 = InputReader("/dev/input/event8", "Joystick 2")


def show_event(player, event, value):
    if event.startswith("ABS_"):
        print(f"{player} | {event}: {value}")
    else:
        state = "PRESSIONADO" if value == 1 else "SOLTO"
        print(f"{player} | {event}: {state}")


def show_error(player, error):
    print(f"ERRO em {player}: {error}")


joystick1.event_received.connect(show_event)
joystick2.event_received.connect(show_event)

joystick1.error_occurred.connect(show_error)
joystick2.error_occurred.connect(show_error)


joystick1.start()
joystick2.start()


def finish():
    print("\nEncerrando leitores...")

    joystick1.stop()
    joystick2.stop()

    app.quit()


timer = QTimer()
timer.setSingleShot(True)
timer.timeout.connect(finish)
timer.start(20000)

print("Teste iniciado por 20 segundos.")
print("Movimente os dois joysticks.")
app.exec()
