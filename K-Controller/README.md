# K-Controller

**Mapeador genérico de gamepad para Linux**

O K-Controller lê controles físicos (USB/Bluetooth) via `evdev` e cria controles virtuais via `uinput`, permitindo:

- Remapear botões por perfil
- Emular identidades Xbox 360, DualShock 4, Nintendo Switch Pro ou SDL Universal
- Usar até 4 controles simultaneamente
- Interface gráfica moderna (PySide6 + QML)

Compatível com qualquer distribuição Linux (kernel com uinput + evdev).

---

## Requisitos

- Python 3.10+
- `PySide6`
- `python-evdev`
- Permissão de leitura em `/dev/input/event*` e escrita em `/dev/uinput`

```bash
# Debian / Ubuntu / Pop!_OS
sudo apt install python3-pyside6.qtquick python3-evdev

# Ou via pip
pip install -r requirements.txt
```

### Permissões (recomendado)

Crie o arquivo `/etc/udev/rules.d/99-k-controller.rules`:

```
KERNEL=="uinput", MODE="0660", GROUP="input", OPTIONS+="static_node=uinput"
KERNEL=="event*", SUBSYSTEM=="input", MODE="0660", GROUP="input"
```

Depois:

```bash
sudo udevadm control --reload-rules
sudo usermod -aG input $USER
# faça logout/login
```

---

## Como executar

```bash
cd K-Controller
python3 main.py
```

---

## Abas da interface

| Aba              | Função                                              |
|------------------|-----------------------------------------------------|
| **Dashboard**    | Visão geral + estado em tempo real dos 4 slots     |
| **Dispositivos** | Lista de controles físicos detectados + refresh    |
| **Editor**       | Visualização ao vivo de botões e eixos             |
| **Perfis**       | Selecionar / criar / importar / exportar / excluir |
| **Configurações**| Deadzone, curva, opções de interface               |
| **Remapeamento** | Mapear botão físico → botão virtual por jogador    |

---

## Perfis embutidos

- **xbox** – identidade Microsoft Xbox 360
- **playstation** – DualShock 4 (símbolos CROSS/CIRCLE/…)
- **switch** – Nintendo Switch Pro (A/B invertidos)
- **sdl_universal** – genérico bem reconhecido por SDL/emuladores

Você pode criar perfis personalizados a partir de qualquer base e salvar mapeamentos por jogador (Joystick 1–4).

---

## Estrutura do projeto

```
K-Controller/
├── main.py
├── requirements.txt
├── app/
│   ├── application.py      # Entry Qt/QML
│   ├── controller_bridge.py
│   └── settings.py
├── backend/
│   ├── controller.py       # Estado canônico
│   ├── device_manager.py
│   ├── event_manager.py
│   ├── input_reader.py
│   ├── profile_manager.py
│   ├── remapper.py
│   └── virtual_gamepad.py  # uinput
├── ui/
│   ├── Main.qml
│   ├── Dashboard.qml
│   ├── DevicesPage.qml     # NOVA
│   ├── EditorPage.qml      # NOVA
│   ├── SettingsPage.qml    # NOVA
│   ├── Profiles.qml
│   ├── Remapping.qml
│   └── components/
└── profiles/               # JSON dos perfis
```

---

## Melhorias nesta versão (1.1)

- Abas **Dispositivos**, **Editor** e **Configurações** implementadas
- Mapa completo de botões (incluindo R3)
- Perfis embutidos com todos os botões definidos
- Settings persistentes (deadzone, curva, etc.)
- Melhor feedback de status e detecção de dispositivos
- Código mais organizado e com mensagens de log claras
- Suporte a hot-unplug (sinal de desconexão)

---

## Limitações conhecidas

- Hotplug completo (plug enquanto o app roda) ainda exige “Atualizar lista”
- Deadzone/curva ainda não são aplicadas em tempo real no virtual pad (preparado na UI)
- Algumas placas Bluetooth podem precisar de drivers extras do sistema

---

Licença: use e modifique livremente.
