# Windows x64 test build (v1.1.0 candidate)

Install 64-bit Python 3.12, then open PowerShell in this folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe glitch.py
```

Test transparent PNG import, hover, extension and a second click outside the app, drag, sleep, language, and restart. Global mouse polling does not consume clicks and may miss very short clicks. Test at different Windows display scaling settings. Local data is under `%LOCALAPPDATA%\DeskPetGlitch`.

Optional: create `assets/AppIcon.ico` from an appropriately licensed original PNG. Build with `cmd /c build-windows.cmd`. Keep the entire `dist\DeskPet-Glitch` folder together; the EXE needs `_internal`. The ZIP is a local test candidate, not signed. Verify dependency notices and complete corresponding source before public binary distribution. No third-party character or icon is provided. macOS code path retained; regression testing required.
