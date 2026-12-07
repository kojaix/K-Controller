#!/usr/bin/env bash
# Build K-Controller as a portable AppImage (x86_64)
# Run this script on a Linux machine (Ubuntu 22.04+ recommended).
#
# Result: dist/K-Controller-x86_64.AppImage
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="$ROOT/packaging/build"
APPDIR="$BUILD/K-Controller.AppDir"
DIST="$ROOT/dist"
PYVER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"

echo "==> Project root: $ROOT"
mkdir -p "$BUILD" "$DIST"

# ---------------------------------------------------------------------------
# 1. Virtualenv with dependencies
# ---------------------------------------------------------------------------
if [[ ! -d "$BUILD/venv" ]]; then
  echo "==> Creating virtualenv..."
  python3 -m venv "$BUILD/venv"
fi
# shellcheck disable=SC1091
source "$BUILD/venv/bin/activate"
pip install -U pip wheel
# Essentials only (no WebEngine) → smaller AppImage
pip install "PySide6-Essentials>=6.5" "shiboken6>=6.5" "evdev>=1.6" pyinstaller

# ---------------------------------------------------------------------------
# 2. PyInstaller (onedir – better for Qt plugins)
# ---------------------------------------------------------------------------
echo "==> Running PyInstaller..."
cd "$ROOT"
rm -rf "$BUILD/pyi"
pyinstaller \
  --noconfirm \
  --clean \
  --name K-Controller \
  --onedir \
  --windowed \
  --distpath "$BUILD/pyi/dist" \
  --workpath "$BUILD/pyi/work" \
  --specpath "$BUILD/pyi" \
  --add-data "ui:ui" \
  --add-data "profiles:profiles" \
  --hidden-import=evdev \
  --hidden-import=PySide6.QtCore \
  --hidden-import=PySide6.QtGui \
  --hidden-import=PySide6.QtQml \
  --hidden-import=PySide6.QtQuick \
  --hidden-import=PySide6.QtQuickControls2 \
  --collect-all PySide6 \
  --collect-all shiboken6 \
  main.py

# ---------------------------------------------------------------------------
# 3. AppDir layout
# ---------------------------------------------------------------------------
echo "==> Assembling AppDir..."
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" \
         "$APPDIR/usr/share/icons/hicolor/256x256/apps"

# Copy PyInstaller tree as the app payload
cp -a "$BUILD/pyi/dist/K-Controller/." "$APPDIR/usr/bin/"

# Desktop entry
cat > "$APPDIR/usr/share/applications/k-controller.desktop" << 'EOF'
[Desktop Entry]
Type=Application
Name=K-Controller
Comment=Generic gamepad mapper for Linux
Exec=K-Controller
Icon=k-controller
Categories=Game;Utility;
Terminal=false
StartupNotify=true
EOF

# Simple icon (placeholder PNG – replace with a real icon if you want)
python3 - << 'PY'
from pathlib import Path
try:
    from PySide6.QtGui import QImage, QPainter, QColor, QFont
    from PySide6.QtCore import Qt, QSize
    img = QImage(256, 256, QImage.Format.Format_ARGB32)
    img.fill(QColor("#1b2838"))
    p = QPainter(img)
    p.setPen(QColor("#3994e8"))
    p.setFont(QFont("Sans", 72, QFont.Weight.Bold))
    p.drawText(img.rect(), Qt.AlignmentFlag.AlignCenter, "KC")
    p.end()
    out = Path("packaging/build/K-Controller.AppDir/usr/share/icons/hicolor/256x256/apps/k-controller.png")
    img.save(str(out))
    print("Icon written:", out)
except Exception as e:
    print("Icon generation skipped:", e)
    # minimal 1x1 png fallback is not ideal; appimagetool may warn
PY

# AppRun
cat > "$APPDIR/AppRun" << 'EOF'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
export PATH="$HERE/usr/bin:$PATH"
# Qt plugins / QML
export QT_PLUGIN_PATH="$HERE/usr/bin/PySide6/Qt/plugins:${QT_PLUGIN_PATH:-}"
export QML2_IMPORT_PATH="$HERE/usr/bin/PySide6/Qt/qml:${QML2_IMPORT_PATH:-}"
export QT_QPA_PLATFORM_PLUGIN_PATH="$HERE/usr/bin/PySide6/Qt/plugins/platforms"
cd "$HERE/usr/bin"
exec "$HERE/usr/bin/K-Controller" "$@"
EOF
chmod +x "$APPDIR/AppRun"

# Top-level desktop + icon symlinks expected by appimagetool
cp "$APPDIR/usr/share/applications/k-controller.desktop" "$APPDIR/k-controller.desktop"
ln -sf "usr/share/icons/hicolor/256x256/apps/k-controller.png" "$APPDIR/k-controller.png" 2>/dev/null || true

# ---------------------------------------------------------------------------
# 4. appimagetool
# ---------------------------------------------------------------------------
TOOL="$BUILD/appimagetool-x86_64.AppImage"
if [[ ! -x "$TOOL" ]]; then
  echo "==> Downloading appimagetool..."
  curl -L -o "$TOOL" \
    "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
  chmod +x "$TOOL"
fi

echo "==> Building AppImage..."
# Extract-and-run works even without FUSE
cd "$BUILD"
ARCH=x86_64 "$TOOL" --appimage-extract-and-run K-Controller.AppDir \
  "$DIST/K-Controller-x86_64.AppImage"

echo
echo "Done:"
ls -lh "$DIST/K-Controller-x86_64.AppImage"
echo
echo "Run with:"
echo "  chmod +x dist/K-Controller-x86_64.AppImage"
echo "  ./dist/K-Controller-x86_64.AppImage"
echo
echo "Note: virtual gamepads still need write access to /dev/uinput"
echo "      (see README – udev rule + group 'input')."
