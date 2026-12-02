#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" != Darwin || "$(uname -m)" != x86_64 ]]; then echo 'This build script targets Intel macOS.'; exit 1; fi
BASE="${1:-python3}"
if [[ ! -x .build-venv/bin/python ]]; then "$BASE" -m venv .build-venv; fi
PY=.build-venv/bin/python
"$PY" -m pip install --only-binary=:all: -r requirements-build.txt
ICON=()
if [[ -f assets/AppIcon.icns ]]; then ICON=(--icon assets/AppIcon.icns); fi
if [[ ${#ICON[@]} -gt 0 ]]; then
  "$PY" -m PyInstaller --noconfirm --clean --windowed --onedir --name 'DeskPet Glitch' --target-arch x86_64 --osx-bundle-identifier com.sanki.deskpetglitch "${ICON[@]}" glitch.py
else
  "$PY" -m PyInstaller --noconfirm --clean --windowed --onedir --name 'DeskPet Glitch' --target-arch x86_64 --osx-bundle-identifier com.sanki.deskpetglitch glitch.py
fi
codesign --verify --deep --strict 'dist/DeskPet Glitch.app'
ditto -c -k --sequesterRsrc --keepParent 'dist/DeskPet Glitch.app' 'dist/DeskPet-Glitch-v1.0.0-macOS-x64.zip'
echo 'Local test build created in dist/. Do not publish binary until dependency license/source obligations and compatibility are checked.'
