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
    border.color: controllerData.connected ? "#354a61" : "#2a3545"
    border.width: 1
    opacity: controllerData.connected ? 1.0 : 0.65

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Text {
                text: panel.controllerName
                color: "#ffffff"
                font.pixelSize: 18
                font.bold: true
                Layout.fillWidth: true
            }
            Text {
                text: panel.controllerData.connected ? "● Conectado" : "○ Desconectado"
                color: panel.controllerData.connected ? "#55d68b" : "#e57373"
                font.pixelSize: 12
            }
        }

        Text {
            text: panel.controllerData.name || ""
            color: "#8193a8"
            font.pixelSize: 11
            elide: Text.ElideRight
            Layout.fillWidth: true
            visible: panel.controllerData.connected && panel.controllerData.name !== panel.controllerName
        }

        Text {
            text: "Botões"
            color: "#a8b5c7"
            font.pixelSize: 13
            font.bold: true
        }

        GridLayout {
            columns: 4
            rowSpacing: 6
            columnSpacing: 6
            Layout.fillWidth: true

            Repeater {
                model: panel.faceButtons.concat([
                    "L1", "R1", "L2", "R2",
                    "L3", "R3", "START", "SELECT", "HOME"
                ])

                delegate: Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 36
                    radius: 7

                    property bool pressed: panel.controllerData.buttons
                        ? panel.controllerData.buttons[modelData] === true
                        : false

                    color: pressed ? "#267c55" : "#354a61"
                    border.color: pressed ? "#55d68b" : "#52677e"
                    border.width: 1

                    Text {
                        anchors.centerIn: parent
                        text: modelData
                        color: "#ffffff"
                        font.pixelSize: 11
                        font.bold: true
                    }
                }
            }
        }

        Text {
            text: "Analógicos"
            color: "#a8b5c7"
            font.pixelSize: 13
            font.bold: true
            topPadding: 4
        }

        Repeater {
            model: ["LEFT_STICK_X", "LEFT_STICK_Y", "RIGHT_STICK_X", "RIGHT_STICK_Y"]

            delegate: RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Text {
                    text: modelData.replace("_", " ")
                    color: "#d5deea"
                    font.pixelSize: 10
                    Layout.preferredWidth: 110
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 8
                    radius: 4
                    color: "#354a61"

                    Rectangle {
                        width: parent.width * (
                            panel.controllerData.axes
                            ? Math.min(1, Math.max(0, panel.controllerData.axes[modelData] / 255))
                            : 0.5
                        )
                        height: parent.height
                        radius: 4
                        color: "#3994e8"
                    }
                }
            }
        }
    }
}
