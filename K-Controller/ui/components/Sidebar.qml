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
        spacing: 8

        Text {
            text: "K-CONTROLLER"
            color: "#ffffff"
            font.pixelSize: 18
            font.bold: true
            leftPadding: 8
            bottomPadding: 20
        }

        Repeater {
            model: [
                { name: "Dashboard",      icon: "⌂" },
                { name: "Dispositivos",   icon: "🎮" },
                { name: "Editor",         icon: "✎" },
                { name: "Perfis",         icon: "▣" },
                { name: "Configurações",  icon: "⚙" },
                { name: "Remapeamento",   icon: "⇄" }
            ]

            delegate: Button {
                width: sidebar.width - 32
                height: 46

                background: Rectangle {
                    radius: 8
                    color: sidebar.currentPage === modelData.name
                           ? "#245b91"
                           : (parent.hovered ? "#263548" : "transparent")
                }

                contentItem: Row {
                    spacing: 14
                    Text {
                        text: modelData.icon
                        color: "#ffffff"
                        font.pixelSize: 18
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

        Item { width: 1; height: 20 }

        // Quick info
        Rectangle {
            width: parent.width
            height: 70
            radius: 10
            color: "#1e2a3a"

            Column {
                anchors.fill: parent
                anchors.margins: 12
                spacing: 4

                Text {
                    text: "Controles"
                    color: "#8193a8"
                    font.pixelSize: 11
                }
                Text {
                    text: connectedControllerCount + " conectado(s)"
                    color: connectedControllerCount > 0 ? "#75e6a8" : "#e57373"
                    font.pixelSize: 14
                    font.bold: true
                }
            }
        }
    }
}
