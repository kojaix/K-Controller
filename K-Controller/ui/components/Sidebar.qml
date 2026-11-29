import QtQuick
import QtQuick.Controls

Rectangle {
    id: sidebar

    width: 230
    color: "#171f2b"

    property string currentPage: "Dashboard"

    signal navigationRequested(string page)

    Column {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10

        Text {
            text: "K-CONTROLLER"
            color: "#ffffff"
            font.pixelSize: 20
            font.bold: true

            leftPadding: 8
            bottomPadding: 25
        }

        Repeater {
            model: [
                { name: "Dashboard", icon: "⌂" },
                { name: "Dispositivos", icon: "🎮" },
                { name: "Editor", icon: "⚙" },
                { name: "Perfis", icon: "▣" },
                { name: "Configurações", icon: "⚙" },
                { name: "Remapeamento", icon: "🎮" }
            ]

            delegate: Button {
                width: sidebar.width - 32
                height: 48

                background: Rectangle {
                    radius: 8

                    color: sidebar.currentPage === modelData.name
                           ? "#245b91"
                           : parent.hovered
                             ? "#263548"
                             : "transparent"
                }

                contentItem: Row {
                    spacing: 14

                    Text {
                        text: modelData.icon
                        color: "#ffffff"
                        font.pixelSize: 19
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Text {
                        text: modelData.name
                        color: "#e5eaf0"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }

                onClicked: {
                    sidebar.currentPage = modelData.name
                    sidebar.navigationRequested(modelData.name)
                }
            }
        }

        Item {
            width: 1
            height: 1
        }
    }
}
