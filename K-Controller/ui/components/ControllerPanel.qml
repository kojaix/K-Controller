import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: panel

    property string controllerName: "Joystick 1"
    property var controllerData: ({})
    property string activeProfile: "xbox"

    property var faceButtons: {
        if (activeProfile === "playstation")
            return ["CROSS", "CIRCLE", "TRIANGLE", "SQUARE"]

        if (activeProfile === "switch")
            return ["B", "A", "X", "Y"]

        return ["A", "B", "X", "Y"]
    }

    radius: 14
    color: "#263548"
    border.color: "#354a61"
    border.width: 1

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 14

        Text {
            text: panel.controllerName
            color: "#ffffff"
            font.pixelSize: 21
            font.bold: true
        }

        Text {
            text: panel.controllerData.connected
                  ? "● Conectado"
                  : "○ Desconectado"
            color: panel.controllerData.connected
                   ? "#55d68b"
                   : "#e57373"
            font.pixelSize: 13
        }

        Text {
            text: "Botões"
            color: "#a8b5c7"
            font.pixelSize: 15
            font.bold: true
        }

        GridLayout {
            columns: 4
            rowSpacing: 8
            columnSpacing: 8
            Layout.fillWidth: true

            Repeater {
                model: panel.faceButtons.concat([
                    "L1", "R1", "L2", "R2",
                    "L3", "R3", "START", "SELECT",
                    "HOME"
                ])

                delegate: Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 42

                    radius: 8

                    property bool pressed:
                        panel.controllerData.buttons
                        ? panel.controllerData.buttons[modelData] === true
                        : false

                    color: pressed ? "#267c55" : "#354a61"

                    border.color: pressed ? "#55d68b" : "#52677e"
                    border.width: 1

                    Text {
                        anchors.centerIn: parent
                        text: modelData
                        color: "#ffffff"
                        font.pixelSize: 13
                        font.bold: true
                    }
                }
            }
        }

        Text {
            text: "Analógicos"
            color: "#a8b5c7"
            font.pixelSize: 15
            font.bold: true
        }

        Repeater {
            model: [
                "LEFT_STICK_X",
                "LEFT_STICK_Y",
                "RIGHT_STICK_X",
                "RIGHT_STICK_Y"
            ]

            delegate: RowLayout {
                Layout.fillWidth: true

                Text {
                    text: modelData
                    color: "#d5deea"
                    font.pixelSize: 11
                    Layout.preferredWidth: 125
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 9
                    radius: 5
                    color: "#354a61"

                    Rectangle {
                        width: parent.width * (
                            panel.controllerData.axes
                            ? panel.controllerData.axes[modelData] / 255
                            : 0.5
                        )
                        height: parent.height
                        radius: 5
                        color: "#3994e8"
                    }
                }
            }
        }
    }
}
