import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page

    Rectangle {
        anchors.fill: parent
        color: "#1b2838"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 22

        Text {
            text: "Configurações"
            color: "#ffffff"
            font.pixelSize: 28
            font.bold: true
        }

        Text {
            text: "Ajuste o comportamento do K-Controller."
            color: "#a8b5c7"
            font.pixelSize: 14
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true

            ColumnLayout {
                width: parent.width
                spacing: 16

                // --- Input ---
                GroupBox {
                    Layout.fillWidth: true
                    title: "Entrada / Analógicos"
                    label: Text {
                        text: "Entrada / Analógicos"
                        color: "#ffffff"
                        font.pixelSize: 15
                        font.bold: true
                    }

                    background: Rectangle {
                        radius: 12
                        color: "#263548"
                        border.color: "#354a61"
                        y: parent.topPadding - parent.bottomPadding
                        width: parent.width
                        height: parent.height - parent.topPadding + parent.bottomPadding
                    }

                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 14

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "Deadzone dos sticks"
                                color: "#c0ccda"
                                font.pixelSize: 14
                                Layout.fillWidth: true
                            }
                            Slider {
                                id: deadzoneSlider
                                from: 0
                                to: 0.4
                                stepSize: 0.01
                                value: appSettings.deadzone
                                Layout.preferredWidth: 200
                                onMoved: appSettings.setDeadzone(value)
                            }
                            Text {
                                text: (deadzoneSlider.value * 100).toFixed(0) + "%"
                                color: "#ffffff"
                                font.pixelSize: 14
                                Layout.preferredWidth: 48
                            }
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "Curva de resposta (1.0 = linear)"
                                color: "#c0ccda"
                                font.pixelSize: 14
                                Layout.fillWidth: true
                            }
                            Slider {
                                id: curveSlider
                                from: 0.3
                                to: 2.5
                                stepSize: 0.05
                                value: appSettings.stickCurve
                                Layout.preferredWidth: 200
                                onMoved: appSettings.setStickCurve(value)
                            }
                            Text {
                                text: curveSlider.value.toFixed(2)
                                color: "#ffffff"
                                font.pixelSize: 14
                                Layout.preferredWidth: 48
                            }
                        }
                    }
                }

                // --- Virtual pads ---
                GroupBox {
                    Layout.fillWidth: true
                    title: "Controles virtuais"
                    label: Text {
                        text: "Controles virtuais"
                        color: "#ffffff"
                        font.pixelSize: 15
                        font.bold: true
                    }

                    background: Rectangle {
                        radius: 12
                        color: "#263548"
                        border.color: "#354a61"
                        y: parent.topPadding - parent.bottomPadding
                        width: parent.width
                        height: parent.height - parent.topPadding + parent.bottomPadding
                    }

                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 12

                        CheckBox {
                            text: "Criar controles virtuais automaticamente ao iniciar"
                            checked: appSettings.autoCreateVirtual
                            onToggled: appSettings.setAutoCreateVirtual(checked)
                            contentItem: Text {
                                text: parent.text
                                color: "#c0ccda"
                                font.pixelSize: 14
                                leftPadding: parent.indicator.width + 8
                                verticalAlignment: Text.AlignVCenter
                            }
                        }

                        Text {
                            text: "Os controles virtuais aparecem como Xbox 360 / DualShock / Switch / SDL Universal conforme o perfil ativo. É necessário permissão de escrita em /dev/uinput."
                            color: "#8193a8"
                            font.pixelSize: 12
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }
                    }
                }

                // --- Interface ---
                GroupBox {
                    Layout.fillWidth: true
                    title: "Interface"
                    label: Text {
                        text: "Interface"
                        color: "#ffffff"
                        font.pixelSize: 15
                        font.bold: true
                    }

                    background: Rectangle {
                        radius: 12
                        color: "#263548"
                        border.color: "#354a61"
                        y: parent.topPadding - parent.bottomPadding
                        width: parent.width
                        height: parent.height - parent.topPadding + parent.bottomPadding
                    }

                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 12

                        CheckBox {
                            text: "Mostrar slots desconectados no Dashboard"
                            checked: appSettings.showDisconnectedSlots
                            onToggled: appSettings.setShowDisconnectedSlots(checked)
                            contentItem: Text {
                                text: parent.text
                                color: "#c0ccda"
                                font.pixelSize: 14
                                leftPadding: parent.indicator.width + 8
                                verticalAlignment: Text.AlignVCenter
                            }
                        }
                    }
                }

                // --- About / Reset ---
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 120
                    radius: 12
                    color: "#263548"

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 18
                        spacing: 10

                        Text {
                            text: "Sobre"
                            color: "#ffffff"
                            font.pixelSize: 15
                            font.bold: true
                        }
                        Text {
                            text: "K-Controller 1.1.0  •  Mapeador genérico de gamepad para Linux\nUsa evdev + uinput. Compatível com qualquer distribuição."
                            color: "#a8b5c7"
                            font.pixelSize: 13
                        }

                        Button {
                            text: "Restaurar padrões"
                            onClicked: appSettings.resetToDefaults()
                        }
                    }
                }
            }
        }
    }
}
