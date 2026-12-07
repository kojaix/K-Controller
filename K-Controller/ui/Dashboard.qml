import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"

Item {
    id: dashboard

    Rectangle {
        anchors.fill: parent
        color: "#1b2838"

        Flickable {
            anchors.fill: parent
            contentWidth: width
            contentHeight: contentColumn.implicitHeight + 64
            clip: true

            Column {
                id: contentColumn
                width: parent.width - 64
                x: 32
                y: 32
                spacing: 22

                Text {
                    text: "Bem-vindo ao K-Controller"
                    color: "#ffffff"
                    font.pixelSize: 28
                    font.bold: true
                }

                Text {
                    text: "Gerencie seus controles e personalize o mapeamento para qualquer jogo ou emulador no Linux."
                    color: "#a8b5c7"
                    font.pixelSize: 15
                    wrapMode: Text.WordWrap
                    width: parent.width
                }

                // Summary cards
                Row {
                    width: parent.width
                    spacing: 18

                    Repeater {
                        model: [
                            {
                                title: "Controles conectados",
                                value: String(connectedControllerCount),
                                description: connectedControllerCount > 0
                                    ? connectedControllerNames.join(", ")
                                    : "Nenhum controle detectado"
                            },
                            {
                                title: "Perfis salvos",
                                value: String(profileManager.availableProfiles.length),
                                description: "Incluindo perfis personalizados"
                            },
                            {
                                title: "Perfil ativo",
                                value: profileManager.activeProfile,
                                description: "Identidade do controle virtual"
                            }
                        ]

                        delegate: Rectangle {
                            width: (contentColumn.width - 36) / 3
                            height: 115
                            radius: 12
                            color: "#263548"

                            Column {
                                anchors.fill: parent
                                anchors.margins: 16
                                spacing: 6

                                Text {
                                    text: modelData.title
                                    color: "#a8b5c7"
                                    font.pixelSize: 13
                                }
                                Text {
                                    text: modelData.value
                                    color: "#ffffff"
                                    font.pixelSize: 24
                                    font.bold: true
                                    elide: Text.ElideRight
                                    width: parent.width
                                }
                                Text {
                                    text: modelData.description
                                    color: "#8193a8"
                                    font.pixelSize: 11
                                    elide: Text.ElideRight
                                    width: parent.width
                                }
                            }
                        }
                    }
                }

                Text {
                    text: "Controles em tempo real"
                    color: "#ffffff"
                    font.pixelSize: 20
                    font.bold: true
                    topPadding: 8
                }

                Flow {
                    width: parent.width
                    spacing: 18

                    Repeater {
                        model: 4

                        ControllerPanel {
                            width: (contentColumn.width - 18) / 2
                            height: 390
                            visible: appSettings.showDisconnectedSlots
                                     || (controllerBridge.controllers["Joystick " + (index + 1)]
                                         && controllerBridge.controllers["Joystick " + (index + 1)].connected)

                            controllerName: "Joystick " + (index + 1)
                            controllerData: controllerBridge.controllers["Joystick " + (index + 1)] || {}
                            activeProfile: profileManager.activeProfile
                        }
                    }
                }
            }
        }
    }
}
