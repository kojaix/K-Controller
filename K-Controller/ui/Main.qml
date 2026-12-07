import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window
import "components"

ApplicationWindow {
    id: window

    visible: true
    width: 1280
    height: 800
    minimumWidth: 960
    minimumHeight: 640

    title: "K-Controller"
    color: "#1b2838"

    // Global status toast
    property string statusText: ""

    Connections {
        target: controllerBridge
        function onStatusMessage(msg) {
            window.statusText = msg
            statusTimer.restart()
        }
    }

    Timer {
        id: statusTimer
        interval: 3500
        onTriggered: window.statusText = ""
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Sidebar {
            id: sidebar
            Layout.preferredWidth: 230
            Layout.fillHeight: true

            onNavigationRequested: function(page) {
                switch (page) {
                case "Dashboard":      pages.currentIndex = 0; break
                case "Dispositivos":   pages.currentIndex = 1; break
                case "Editor":         pages.currentIndex = 2; break
                case "Perfis":         pages.currentIndex = 3; break
                case "Configurações":  pages.currentIndex = 4; break
                case "Remapeamento":   pages.currentIndex = 5; break
                }
            }
        }

        StackLayout {
            id: pages
            Layout.fillWidth: true
            Layout.fillHeight: true

            Dashboard {}
            DevicesPage {}
            EditorPage {}
            Profiles {}
            SettingsPage {}
            Remapping {}
        }
    }

    // Status bar
    Rectangle {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: statusText !== "" ? 32 : 0
        color: "#0f1923"
        visible: statusText !== ""

        Text {
            anchors.centerIn: parent
            text: window.statusText
            color: "#75e6a8"
            font.pixelSize: 13
        }

        Behavior on height { NumberAnimation { duration: 180 } }
    }
}
