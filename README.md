# DeskPet Glitch

Turn any image into a funny interactive desktop pet :)

A glitch desktop creature through real-time image deformation and mouse-driven interaction. Fully offline. No internet connection required.

[![Download macOS](https://img.shields.io/badge/Download-macOS-black?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/sanki0222/DeskPet/releases/download/v1.0.0/DeskPet-Glitch-v1.0.0-macOS-x64.zip)
[![Download Windows](https://img.shields.io/badge/Download-Windows-black?style=for-the-badge&logo=data:image/svg%2Bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0wIDBoMTF2MTFIMHpNMTMgMGgxMXYxMUgxM3pNMCAxM2gxMXYxMUgwek0xMyAxM2gxMXYxMUgxM3oiLz48L3N2Zz4%3D)](https://github.com/sanki0222/DeskPet/releases/download/v1.0.0_win/DeskPet-Glitch-v1.1.0-Windows-x64.zip)

## Installation & First Launch

### macOS

1. Download and unzip the macOS version.
2. Right-click (or Control-click) `DeskPet Glitch.app` and select **Open**.
3. If macOS displays a security warning, go to **System Preferences → Security & Privacy → General** and click **Open Anyway**.
4. If necessary, right-click the app and select **Open** again.

On newer macOS versions, this option is located under **System Settings → Privacy & Security**.

The app is not currently signed with an Apple Developer ID or notarized, so macOS may display an unidentified developer warning on first launch. Only proceed if you trust the download source.

### Windows

1. Download and unzip the Windows version.
2. Open the extracted folder.
3. Double-click `DeskPet-Glitch.exe`.

Keep the `_internal` folder alongside the executable.

Windows SmartScreen may display a warning because the application is not digitally signed.

### System Requirements

- macOS: Tested on Intel macOS Catalina 10.15.7.
- Windows: Tested on Windows 11 x64.
- Apple Silicon and Linux compatibility have not yet been verified.

**No Python installation, internet connection, API keys or additional software required to run the standalone apps.**

<p align="center">
  <img src="./Demonstration.gif" width="48%">
  <img src="./Demonstration%202.gif" width="48%">
</p>

## Interactions

- Idle: irregular twitching and occasional sudden deformation.
- Hover: localised compression around the cursor.
- Click: extend the head (or any part from the body you can select) toward the cursor; click again to retract.
- Drag: rapid rotation with inertia.
- Sleep: subtle tremors, scaling and intermittent ghosting.
- Right-click: settings, retract head or quit.

Import a transparent PNG for best results. (The auto AI background remove version is developing..........) Adjust the head height to match the character. Imported images stay on your computer. The interface language now supports Chinese and English.

## Run from source

The original prototype was tested on Intel macOS Catalina 10.15.7. Apple Silicon and other platforms are unverified. (Sorryyyy for my oldddd system version)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python glitch.py
```

Use a compatible Intel Python installation (the original environment used Python 3.13). User data is saved under `~/Library/Application Support/DeskPetGlitch/`.

## Build a local macOS test app

```sh
bash build.command /path/to/compatible/python3
```

Optionally place an appropriately licensed `AppIcon.icns` in `assets/` before building. The resulting app and ZIP appear in `dist/`. The build is not Developer ID signed or notarized. Before distributing binaries, verify the bundled dependencies' licenses, notices and corresponding-source obligations; see THIRD_PARTY.md.

## License

GPL-3.0-only for project code. Third-party dependencies retain their own licenses. No third-party character images are included.

Created by Sanki. Original concept, interaction design and iterative testing with AI-assisted coding. (Thank you ChatGPT:))))
