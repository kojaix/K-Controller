import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

Item {
    id: page
    property string profileToDelete: ""
    property string profileToExport: ""
    property string profileToEdit: ""
    property string editProfileName: ""
    property string editProfileDescription: ""

    Rectangle {
        anchors.fill: parent
        color: "#1b2838"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 22

        Text {
            text: "Perfis de controle"
            color: "#ffffff"
            font.pixelSize: 28
            font.bold: true
        }

        Text {
            text: "Escolha o padrão de controle que deseja utilizar."
            color: "#a8b5c7"
            font.pixelSize: 15
        }

        Button {
            text: "Importar perfil"

            onClicked: {
                importDialog.open()
            }
        }

       ScrollView {
           Layout.fillWidth: true
           Layout.fillHeight: true
           clip: true

           ScrollBar.vertical.policy: ScrollBar.AsNeeded

           ColumnLayout {
               width: parent.width
               spacing: 12

               Repeater {
                   model: profileManager.availableProfiles

            delegate: Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125

                radius: 12

                color: profileManager.activeProfile === modelData.id
                       ? "#245b91"
                       : "#263548"

                border.width: 1
                border.color: profileManager.activeProfile === modelData.id
                              ? "#3994e8"
                              : "#354a61"

                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 18

                    Rectangle {
                        Layout.preferredWidth: 58
                        Layout.preferredHeight: 58
                        radius: 12
                        color: "#354a61"

                        Text {
                            anchors.centerIn: parent

                            text: {
                                if (modelData.id === "xbox")
                                    return "X"
                                if (modelData.id === "playstation")
                                    return "△"
                                return "N"
                            }

                            color: "#ffffff"
                            font.pixelSize: 27
                            font.bold: true
                        }
                    }

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 7

                        Text {
                            text: modelData.name
                            color: "#ffffff"
                            font.pixelSize: 19
                            font.bold: true
                        }

                        Text {
                            text: modelData.description
                            color: "#c0ccda"
                            font.pixelSize: 13
                        }

                        Text {
                            text: profileManager.activeProfile === modelData.id
                                  ? "● Perfil ativo"
                                  : "Disponível"
                            color: profileManager.activeProfile === modelData.id
                                   ? "#75e6a8"
                                   : "#a8b5c7"
                            font.pixelSize: 12
                        }
                    }

                    Button {
                        text: profileManager.activeProfile === modelData.id
                              ? "Selecionado"
                              : "Selecionar"

                        enabled: profileManager.activeProfile !== modelData.id

                        onClicked: {
                            profileManager.set_active_profile(modelData.id)
                        }
                    }
                    
                    Button {
                        text: "Editar"
                        visible: !["xbox", "playstation", "switch"].includes(modelData.id)
                        onClicked: {
                            page.profileToEdit = modelData.id
                            page.editProfileName = modelData.name
                            page.editProfileDescription = modelData.description
                            editNameField.text = modelData.name
                            editDescriptionField.text = modelData.description
                            editProfileDialog.open()
                        }
                    }

                    Button {
                        text: "Exportar"

                        visible: !["xbox", "playstation", "switch"].includes(modelData.id)

                        onClicked: {
                            page.profileToExport = modelData.id
                            exportDialog.open()
                        }
                    }

                    Button {
                        text: "Excluir"

                        visible: !["xbox", "playstation", "switch", "sdl_universal"].includes(modelData.id)

                        onClicked: {
                            page.profileToDelete = modelData.id
                            confirmDeleteDialog.open()
                        }
                     }

                   }
               }
           }

                   }
       }
    }
        Dialog {
        id: confirmDeleteDialog

        title: "Excluir perfil"
        modal: true
        anchors.centerIn: parent

        standardButtons: Dialog.Yes | Dialog.No

        Label {
            text: "Deseja realmente excluir este perfil?"
        }

        onAccepted: {
            profileManager.delete_profile(page.profileToDelete)
            page.profileToDelete = ""
        }
    }
     FileDialog {
        id: importDialog

        title: "Importar perfil"
        nameFilters: ["Arquivos JSON (*.json)"]
        fileMode: FileDialog.OpenFile

        onAccepted: {
            const filePath = decodeURIComponent(selectedFile.toString().replace("file://", ""))
            const success = profileManager.import_profile(filePath)

            if (success) {
                console.log("Perfil importado com sucesso!")
            } else {
                console.log("Falha ao importar perfil.")
            }
        }
    }

    FileDialog {
    id: exportDialog
    title: "Exportar perfil"
    nameFilters: ["Arquivos JSON (*.json)"]
    fileMode: FileDialog.SaveFile

    onAccepted: {
        const filePath = decodeURIComponent(selectedFile.toString().replace("file://", ""))
        const success = profileManager.export_profile(page.profileToExport, filePath)

        if (success) console.log("Perfil exportado com sucesso!")
        else console.log("Falha ao exportar perfil.")

        page.profileToExport = ""
    }
}

    Dialog {
    id: editProfileDialog
    title: "Editar perfil"
    modal: true
    anchors.centerIn: parent
    standardButtons: Dialog.Ok | Dialog.Cancel

    width: 400

    ColumnLayout {
        anchors.fill: parent
        spacing: 12

        TextField {
            id: editNameField
            Layout.fillWidth: true
            placeholderText: "Nome do perfil"
        }

        TextArea {
            id: editDescriptionField
            Layout.fillWidth: true
            Layout.preferredHeight: 100
            placeholderText: "Descrição"
            wrapMode: TextArea.Wrap
        }
    }

    onAccepted: {
        const success = profileManager.edit_profile(
            page.profileToEdit,
            editNameField.text,
            editDescriptionField.text
        )

        if (success)
            console.log("Perfil atualizado com sucesso!")
        else
            console.log("Falha ao atualizar perfil.")

        page.profileToEdit = ""
    }
}

}
