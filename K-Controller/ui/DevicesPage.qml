import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page

    property var deviceList: []

    function refresh() {
        deviceList = deviceManager.get_devices()
        controllerBridge.refresh_devices()
    }

    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        color: "#1b2838"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 20

        RowLayout {
            Layout.fillWidth: true

            ColumnLayout {
                spacing: 4
                Text {
                    text: "Dispositivos"
                    color: "#ffffff"
                    font.pixelSize: 28
                    font.bold: true
                }
                Text {
                    text: "Controles físicos detectados pelo sistema."
                    color: "#a8b5c7"
                    font.pixelSize: 14
                }
            }

            Item { Layout.fillWidth: true }

            Button {
                text: "Atualizar lista"
                onClicked: page.refresh()
            }
        }

        // Stats
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 70
            radius: 12
            color: "#263548"

            RowLayout {
                anchors.fill: parent
                anchors.margins: 18
                spacing: 30

                Column {
                    Text { text: "Detectados"; color: "#a8b5c7"; font.pixelSize: 12 }
                    Text {
                        text: String(page.deviceList.length)
                        color: "#ffffff"
                        font.pixelSize: 22
                        font.bold: true
                    }
                }
                Column {
                    Text { text: "Slots ativos"; color: "#a8b5c7"; font.pixelSize: 12 }
                    Text {
                        text: "até 4"
                        color: "#ffffff"
                        font.pixelSize: 22
                        font.bold: true
                    }
                }
                Item { Layout.fillWidth: true }
                Text {
                    text: page.deviceList.length === 0
                          ? "Conecte um controle USB ou Bluetooth"
                          : "Os primeiros 4 dispositivos são atribuídos automaticamente"
                    color: "#8193a8"
                    font.pixelSize: 13
                }
            }
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true

            ColumnLayout {
                width: parent.width
                spacing: 12

                Repeater {
                    model: page.deviceList

                    delegate: Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 100
                        radius: 12
                        color: "#263548"
                        border.color: "#354a61"
                        border.width: 1

                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 18
                            spacing: 16

                            Rectangle {
                                Layout.preferredWidth: 52
                                Layout.preferredHeight: 52
                                radius: 10
                                color: "#354a61"
                                Text {
                                    anchors.centerIn: parent
                                    text: "🎮"
                                    font.pixelSize: 24
                                }
                            }

                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 4

                                Text {
                                    text: modelData.name
                                    color: "#ffffff"
                                    font.pixelSize: 16
                                    font.bold: true
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                                Text {
                                    text: "Path: " + modelData.path
                                    color: "#a8b5c7"
                                    font.pixelSize: 12
                                }
                                Text {
                                    text: "Vendor: 0x" + modelData.vendor.toString(16).padStart(4, "0")
                                          + "  Product: 0x" + modelData.product.toString(16).padStart(4, "0")
                                          + (modelData.phys ? "  Phys: " + modelData.phys : "")
                                    color: "#8193a8"
                                    font.pixelSize: 11
                                }
                            }

                            Rectangle {
                                Layout.preferredWidth: 90
                                Layout.preferredHeight: 28
                                radius: 6
                                color: "#1a3a2a"
                                Text {
                                    anchors.centerIn: parent
                                    text: "Joystick " + (index + 1)
                                    color: "#75e6a8"
                                    font.pixelSize: 12
                                    font.bold: true
                                }
                            }
                        }
                    }
                }

                // Empty state
                Item {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 180
                    visible: page.deviceList.length === 0

                    Column {
                        anchors.centerIn: parent
                        spacing: 12
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: "Nenhum controle encontrado"
                            color: "#a8b5c7"
                            font.pixelSize: 18
                        }
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: "Verifique se o dispositivo está conectado e se o usuário tem permissão para ler /dev/input."
                            color: "#8193a8"
                            font.pixelSize: 13
                        }
                    }
                }
            }
        }
    }
}
