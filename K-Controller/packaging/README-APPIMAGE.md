# Gerar AppImage do K-Controller

O AppImage embute Python, PySide6 (Essentials) e `evdev`.  
Não precisa instalar dependências no sistema alvo.

## Requisitos no PC de build

- Linux x86_64 (Ubuntu 22.04+ ou similar)
- Python 3.10+
- `python3-venv`, `curl`
- ~2 GB livres em disco durante o build

```bash
sudo apt install python3-venv python3-pip curl
```

## Build

```bash
cd K-Controller-improved
chmod +x packaging/build-appimage.sh
./packaging/build-appimage.sh
```

Saída:

```
dist/K-Controller-x86_64.AppImage
```

## Uso

```bash
chmod +x dist/K-Controller-x86_64.AppImage
./dist/K-Controller-x86_64.AppImage
```

### Permissões de gamepad (ainda necessárias)

O AppImage **não** contorna permissões do kernel. Para criar controles virtuais:

```bash
# /etc/udev/rules.d/99-k-controller.rules
KERNEL=="uinput", MODE="0660", GROUP="input", OPTIONS+="static_node=uinput"
KERNEL=="event*", SUBSYSTEM=="input", MODE="0660", GROUP="input"
```

```bash
sudo udevadm control --reload-rules
sudo usermod -aG input $USER
# logout / login
```

## Tamanho esperado

- Com PySide6-Essentials: tipicamente **120–220 MB**
- Sem WebEngine (não usamos) para manter menor

## Problemas comuns

| Problema | Solução |
|----------|---------|
| `fuse: failed to open` | Use o arquivo normalmente; o script já usa `--appimage-extract-and-run` no build. No host, instale `libfuse2` se precisar montar. |
| App abre mas sem virtual pad | Permissão em `/dev/uinput` (grupo `input`). |
| QML não carrega | Rebuild com o script (ele inclui pasta `ui/` via `--add-data`). |
