import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    color: "#1b2838"

    ScrollView {
        anchors.fill: parent
        anchors.margins: 30
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 20

            Text {
                text: "Remapeamento de Controles"
                color: "white"
                font.pixelSize: 28
                font.bold: true
            }

            Text {
                text: "Personalize os botões de cada controle (até 4)."
                color: "#aab7c4"
                font.pixelSize: 15
            }

            // Seletor de controle (agora 1 a 4)
            ComboBox {
                id: controllerSelector
                model: ["Joystick 1", "Joystick 2", "Joystick 3", "Joystick 4"]
                Layout.preferredWidth: 250

                onCurrentTextChanged: {
                    for (let i = 0; i < buttonRepeater.count; i++) {
                        let item = buttonRepeater.itemAt(i)
                        if (item) item.refreshMapping()
                    }
                }
            }

            // ========== Editar perfil salvo ==========
            Text {
                text: "Editar perfil salvo"
                color: "white"
                font.bold: true
                font.pixelSize: 16
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 200
                color: "#263548"
                radius: 10

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8

                    ComboBox {
                        id: editProfileSelector
                        Layout.fillWidth: true
                        model: profileManager.availableProfiles.filter(
                            p => !["xbox", "playstation", "switch", "sdl_universal"].includes(p.id)
                        )
                        textRole: "name"
                        valueRole: "id"
                    }

                    RowLayout {
                        Button {
                            text: "Carregar para edição"
                            onClicked: {
                                if (editProfileSelector.currentIndex < 0) {
                                    editStatus.text = "Selecione um perfil."
                                    return
                                }
                                const profileId = editProfileSelector.currentValue
                                const success = controllerBridge.begin_profile_mapping_edit(profileId)
                                editStatus.text = success
                                    ? "Perfil carregado. Altere os botões abaixo."
                                    : "Não foi possível carregar o perfil."

                                if (success) {
                                    for (let i = 0; i < buttonRepeater.count; i++) {
                                        let item = buttonRepeater.itemAt(i)
                                        if (item) item.refreshMapping()
                                    }
                                }
                            }
                        }

                        Button {
                            text: "Salvar alterações"
                            onClicked: {
                                const profileId = editProfileSelector.currentValue
                                if (!profileId) {
                                    editStatus.text = "Selecione um perfil."
                                    return
                                }
                                const success = controllerBridge.save_profile_mappings(profileId)
                                editStatus.text = success ? "Alterações salvas com sucesso!" : "Não foi possível salvar."
                            }
                        }

                        Button {
                            text: "Cancelar"
                            onClicked: {
                                controllerBridge.cancel_profile_mapping_edit()
                                editStatus.text = "Edição cancelada."
                                for (let i = 0; i < buttonRepeater.count; i++) {
                                    let item = buttonRepeater.itemAt(i)
                                    if (item) item.refreshMapping()
                                }
                            }
                        }
                    }

                    Text {
                        id: editStatus
                        color: "#aab7c4"
                        font.pixelSize: 12
                    }
                }
            }

            // ========== Criar novo perfil ==========
            Text {
                text: "Criar novo perfil"
                color: "white"
                font.bold: true
                font.pixelSize: 16
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 180
                color: "#263548"
                radius: 10

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8

                    TextField {
                        id: profileName
                        Layout.fillWidth: true
                        placeholderText: "Nome do novo perfil"
                    }

                    TextField {
                        id: profileDescription
                        Layout.fillWidth: true
                        placeholderText: "Descrição do perfil"
                    }

                    Text {
                        text: "Perfil-base"
                        color: "#aab7c4"
                        font.pixelSize: 12
                    }

                    ComboBox {
                        id: baseProfile
                        Layout.fillWidth: true
                        model: ["Xbox", "PlayStation", "Nintendo Switch", "SDL Universal"]
                    }

                    Button {
                        text: "Salvar como novo perfil"
                        onClicked: {
                            if (profileName.text.trim() === "") {
                                profileStatus.text = "Digite um nome para o perfil."
                                return
                            }

                            const baseIds = ["xbox", "playstation", "switch", "sdl_universal"]
                            const success = controllerBridge.save_custom_profile(
                                profileName.text,
                                profileDescription.text,
                                baseIds[baseProfile.currentIndex]
                            )

                            if (success) {
                                profileStatus.text = "Perfil salvo com sucesso!"
                                profileName.text = ""
                                profileDescription.text = ""
                            } else {
                                profileStatus.text = "Não foi possível salvar o perfil."
                            }
                        }
                    }

                    Text {
                        id: profileStatus
                        color: "#aab7c4"
                        font.pixelSize: 12
                    }
                }
            }

            // ========== Lista de botões ==========
            Text {
                text: "Mapeamento de botões"
                color: "white"
                font.pixelSize: 20
                font.bold: true
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 10

                Repeater {
                    id: buttonRepeater
                    model: [
                        "A", "B", "X", "Y",
                        "L1", "R1", "L2", "R2",
                        "L3", "R3",
                        "SELECT", "START", "HOME"
                    ]

                    delegate: Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 55
                        color: "#263548"
                        radius: 8

                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 12

                            Text {
                                text: modelData
                                color: "white"
                                font.pixelSize: 15
                                Layout.fillWidth: true
                            }

                            Text {
                                text: "→"
                                color: "#aab7c4"
                                font.pixelSize: 18
                            }

                            ComboBox {
                                id: mappingSelector
                                property string physicalButton: modelData

                                model: [
                                    "A", "B", "X", "Y",
                                    "L1", "R1", "L2", "R2",
                                    "L3", "R3",
                                    "SELECT", "START", "HOME"
                                ]
                                Layout.preferredWidth: 160

                                function refreshMapping() {
                                    const mapped = controllerBridge.get_button_mapping(
                                        controllerSelector.currentText,
                                        physicalButton
                                    )
                                    const index = find(mapped)
                                    if (index >= 0) currentIndex = index
                                }

                                Component.onCompleted: refreshMapping()

                                onActivated: function(index) {
                                    controllerBridge.set_button_mapping(
                                        controllerSelector.currentText,
                                        physicalButton,
                                        currentText
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
