import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window
import "components"

ApplicationWindow {
    id: window

    visible: true
    width: 1200
    height: 750
    minimumWidth: 900
    minimumHeight: 600

    title: "K-Controller"
    color: "#1b2838"

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Sidebar {
            id: sidebar

            Layout.preferredWidth: 230
            Layout.fillHeight: true

            onNavigationRequested: function(page) {
                switch (page) {
                case "Dashboard":
                    pages.currentIndex = 0
                    break
                case "Dispositivos":
                    pages.currentIndex = 1
                    break
                case "Editor":
                    pages.currentIndex = 2
                    break
                case "Perfis":
                    pages.currentIndex = 3
                    break
                case "Configurações":
                    pages.currentIndex = 4
                    break
                case "Remapeamento":
                    pages.currentIndex = 5
                    break
                }
            }
        }

        StackLayout {
            id: pages

            Layout.fillWidth: true
            Layout.fillHeight: true

            Dashboard {}

            Item {
                Text {
                    anchors.centerIn: parent
                    text: "Dispositivos"
                    color: "white"
                    font.pixelSize: 28
                }
            }

            Item {
                Text {
                    anchors.centerIn: parent
                    text: "Editor de controles"
                    color: "white"
                    font.pixelSize: 28
                }
            }

            Profiles {}

            Item {
                Text {
                    anchors.centerIn: parent
                    text: "Configurações"
                    color: "white"
                    font.pixelSize: 28
                }
            }
            
            Remapping {}
            
        }
    }
}
