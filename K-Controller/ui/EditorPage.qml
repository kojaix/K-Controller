import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page

    property string selectedPlayer: "Joystick 1"
    property string lastPressed: ""

    Rectangle {
        anchors.fill: parent
        color: "#1b2838"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 18

        Text {
            text: "Editor de Controles"
            color: "#ffffff"
            font.pixelSize: 28
            font.bold: true
        }

        Text {
            text: "Pressione botões no controle físico para ver o mapeamento em tempo real. Use o Remapeamento para alterar os destinos."
            color: "#a8b5c7"
            font.pixelSize: 14
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        RowLayout {
            spacing: 16
            Text { text: "Controle:"; color: "#c0ccda"; font.pixelSize: 14 }
            ComboBox {
                id: playerSelector
                model: ["Joystick 1", "Joystick 2", "Joystick 3", "Joystick 4"]
                Layout.preferredWidth: 180
                onCurrentTextChanged: page.selectedPlayer = currentText
            }
        }

        // Live feedback
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 70
            radius: 12
            color: "#263548"

            RowLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 20

                Text {
                    text: "Último botão físico:"
                    color: "#a8b5c7"
                    font.pixelSize: 14
                }
                Text {
                    text: page.lastPressed || "—"
                    color: "#ffffff"
                    font.pixelSize: 20
                    font.bold: true
                }
                Text {
                    text: page.lastPressed
                          ? ("→  " + controllerBridge.get_button_mapping(page.selectedPlayer, page.lastPressed))
                          : ""
                    color: "#75e6a8"
                    font.pixelSize: 18
                }
                Item { Layout.fillWidth: true }
            }
        }

        // Button grid + sticks
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true

            ColumnLayout {
                width: parent.width
                spacing: 20

                Text {
                    text: "Botões"
                    color: "#ffffff"
                    font.pixelSize: 18
                    font.bold: true
                }

                Flow {
                    Layout.fillWidth: true
                    spacing: 10

                    Repeater {
                        model: [
                            "A", "B", "X", "Y",
                            "L1", "R1", "L2", "R2",
                            "L3", "R3",
                            "SELECT", "START", "HOME"
                        ]

                        delegate: Rectangle {
                            width: 100
                            height: 56
                            radius: 10

                            property bool pressed: {
                                var data = controllerBridge.controllers[page.selectedPlayer]
                                return data && data.buttons && data.buttons[modelData] === true
                            }

                            color: pressed ? "#267c55" : "#354a61"
                            border.color: pressed ? "#55d68b" : "#52677e"
                            border.width: 1

                            Column {
                                anchors.centerIn: parent
                                spacing: 2
                                Text {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    text: modelData
                                    color: "#ffffff"
                                    font.pixelSize: 14
                                    font.bold: true
                                }
                                Text {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    text: controllerBridge.get_button_mapping(page.selectedPlayer, modelData)
                                    color: "#a8b5c7"
                                    font.pixelSize: 11
                                    visible: controllerBridge.get_button_mapping(page.selectedPlayer, modelData) !== modelData
                                }
                            }

                            // Capture last pressed via property binding change
                            onPressedChanged: {
                                if (pressed)
                                    page.lastPressed = modelData
                            }
                        }
                    }
                }

                Text {
                    text: "Analógicos"
                    color: "#ffffff"
                    font.pixelSize: 18
                    font.bold: true
                    topPadding: 10
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 10

                    Repeater {
                        model: [
                            "LEFT_STICK_X", "LEFT_STICK_Y",
                            "RIGHT_STICK_X", "RIGHT_STICK_Y",
                            "L2_AXIS", "R2_AXIS",
                            "DPAD_X", "DPAD_Y"
                        ]

                        delegate: RowLayout {
                            Layout.fillWidth: true
                            spacing: 12

                            Text {
                                text: modelData
                                color: "#d5deea"
                                font.pixelSize: 12
                                Layout.preferredWidth: 130
                            }

                            Rectangle {
                                Layout.fillWidth: true
                                height: 12
                                radius: 6
                                color: "#354a61"

                                property real axisValue: {
                                    var data = controllerBridge.controllers[page.selectedPlayer]
                                    if (!data || !data.axes) return 0.5
                                    var v = data.axes[modelData]
                                    if (modelData.startsWith("DPAD") || modelData.endsWith("_AXIS"))
                                        return (v + 1) / 2   // rough normalize for display
                                    return v / 255.0
                                }

                                Rectangle {
                                    width: Math.max(4, parent.width * Math.min(1, Math.max(0, parent.axisValue)))
                                    height: parent.height
                                    radius: 6
                                    color: "#3994e8"
                                }
                            }

                            Text {
                                property var data: controllerBridge.controllers[page.selectedPlayer]
                                text: data && data.axes ? String(data.axes[modelData]) : "—"
                                color: "#8193a8"
                                font.pixelSize: 12
                                Layout.preferredWidth: 50
                                horizontalAlignment: Text.AlignRight
                            }
                        }
                    }
                }
            }
        }
    }

    // Listen to events for the selected player
    Connections {
        target: controllerBridge
        function onControllerEvent(player, type, name, value) {
            if (player === page.selectedPlayer && type === "button" && value === true)
                page.lastPressed = name
        }
    }
}
