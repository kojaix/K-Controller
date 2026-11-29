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
                    text: "Gerencie seus controles e personalize sua experiência."
                    color: "#a8b5c7"
                    font.pixelSize: 15
                }

                // Cards de resumo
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
                            }
                        ]

                        delegate: Rectangle {
                            width: (contentColumn.width - 18) / 2
                            height: 120
                            radius: 12
                            color: "#263548"

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 8

                                Text {
                                    text: modelData.title
                                    color: "#a8b5c7"
                                    font.pixelSize: 14
                                }

                                Text {
                                    text: modelData.value
                                    color: "#ffffff"
                                    font.pixelSize: 26
                                    font.bold: true
                                }

                                Text {
                                    text: modelData.description
                                    color: "#8193a8"
                                    font.pixelSize: 12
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
                    font.pixelSize: 21
                    font.bold: true
                }

                // Painéis dinâmicos (1 a 4)
                Flow {
                    width: parent.width
                    spacing: 18

                    Repeater {
                        model: 4

                        ControllerPanel {
                            width: (contentColumn.width - 18) / 2
                            height: 410

                            // Só mostra se o slot existir
                            visible: controllerBridge.controllers.hasOwnProperty("Joystick " + (index + 1))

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
