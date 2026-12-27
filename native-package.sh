#!/usr/bin/env bash
set -euo pipefail
name=CustomX-H35-First-Install
mkdir -p release
chmod -R a+rX kit
verify_payload() {
  for f in CustomX.bin Launcher.bin partitions.bin bootloader.bin manifest.json; do
    cmp "kit/h35-kit/$f" "$1/$f"
  done
}
cat > entry.py <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys._MEIPASS) / "wizard.zip"))
import wizard
sys.exit(wizard.main())
PY
icon=kit/icon.png
if [[ $(uname) == Darwin ]]; then icon=kit/icon.icns; fi
python -m PyInstaller --noconfirm --onedir --windowed --name "$name" --icon "$icon" \
  --collect-all esptool --hidden-import serial.tools.list_ports --hidden-import plistlib --hidden-import termios --hidden-import fcntl --hidden-import array --hidden-import re \
  --hidden-import PySide6.QtWidgets --hidden-import PySide6.QtSvg --hidden-import PySide6.QtGui \
  --hidden-import hashlib --hidden-import json --hidden-import datetime --hidden-import threading \
  --add-data kit/wizard.zip:. --add-data kit/h35-kit:h35-kit --add-data kit/photos:photos \
  --add-data kit/flags:flags entry.py
if [[ $(uname) == Darwin ]]; then
  app="dist/$name.app"
  codesign --force --sign - "$app"
  codesign --verify --deep --strict "$app"
  mkdir dmg
  ditto "$app" "dmg/$name.app"
  ln -s /Applications dmg/Applications
  image="release/$name-macOS-$(uname -m).dmg"
  hdiutil create -volname "CustomX H35 Installer" -srcfolder dmg -format UDZO "$image"
  mount=$(mktemp -d)
  hdiutil attach -nobrowse -readonly -mountpoint "$mount" "$image"
  binary="$mount/$name.app/Contents/MacOS/$name"
  lipo "$binary" -verify_arch "$(uname -m)"
  verify_payload "$mount/$name.app/Contents/Resources/h35-kit"
  QT_QPA_PLATFORM=offscreen "$binary" --check
  hdiutil detach "$mount"
  exit
fi
mkdir -p deb/opt deb/DEBIAN deb/usr/share/{applications,pixmaps}
cp -a "dist/$name" deb/opt/customx-h35
cat > deb/DEBIAN/control <<'EOF'
Package: customx-h35-installer
Version: 0.6.0
Architecture: amd64
Maintainer: AlphaStudioDE
Depends: libc6 (>= 2.35), libxcb-shape0, libxcb-cursor0, libxkbcommon-x11-0, libegl1, libgl1, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-render-util0
Description: CustomX first-install wizard for Hanboost T1 Pro H35
EOF
cat > deb/usr/share/applications/customx-h35.desktop <<EOF
[Desktop Entry]
Type=Application
Name=CustomX H35 Installer
Exec=/opt/customx-h35/$name
Icon=customx-h35
Categories=Utility;
Terminal=false
EOF
cp kit/icon.png deb/usr/share/pixmaps/customx-h35.png
dpkg-deb -Zgzip --root-owner-group --build deb "release/$name-linux-amd64.deb"
dpkg-deb -x "release/$name-linux-amd64.deb" checked
verify_payload "checked/opt/customx-h35/_internal/h35-kit"
xvfb-run -a "checked/opt/customx-h35/$name" --check
mkdir -p AppDir/usr/lib
cp -a "dist/$name" AppDir/usr/lib/customx-h35
cp kit/icon.png AppDir/customx-h35.png
sed "s|Exec=.*|Exec=$name|" deb/usr/share/applications/customx-h35.desktop > AppDir/customx-h35.desktop
cat > AppDir/AppRun <<'EOF'
#!/bin/sh
exec "$(dirname "$0")/usr/lib/customx-h35/CustomX-H35-First-Install" "$@"
EOF
chmod +x AppDir/AppRun
curl -fsSL --retry 3 https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage -o tool
curl -fsSL --retry 3 https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64 -o runtime
echo 'e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03  tool' | sha256sum -c
echo '617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46  runtime' | sha256sum -c
chmod +x tool
./tool --appimage-extract >/dev/null
image="release/$name-linux-x86_64.AppImage"
ARCH=x86_64 ./squashfs-root/AppRun --runtime-file "$PWD/runtime" AppDir "$image"
(mkdir inspected && cd inspected && "../$image" --appimage-extract >/dev/null)
verify_payload "inspected/squashfs-root/usr/lib/customx-h35/_internal/h35-kit"
xvfb-run -a "$image" --appimage-extract-and-run --check
