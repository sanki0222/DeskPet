# DeskPet Glitch

Turn any image into a funny interactive desktop pet :)

An glitch desktop creature through real-time image deformation and mouse-driven interaction. Fully offline, with no internet.

<img width="400" height="371" alt="Demonstration" src="https://github.com/user-attachments/assets/fe4baf5f-a26d-4623-9e7e-c3c6481e8f65" />

<img width="400" height="460" alt="Demonstration 2" src="https://github.com/user-attachments/assets/ef483417-a824-4cad-beef-5a8919020215" />

## Interactions

- Idle: irregular twitching and occasional sudden deformation.
- Hover: localised compression around the cursor.
- Click: extend the head (or any part from the body you can select) toward the cursor; click again to retract.
- Drag: rapid rotation with inertia.
- Sleep: subtle tremors, scaling and intermittent ghosting.
- Right-click: settings, retract head or quit.

Import a transparent PNG for best results. (The auto AI background remove version is developing..........) Adjust the head height to match the character. Imported images stay on your computer. The interface language now supports Chinese and English.

## Run from source

The original prototype was tested on Intel macOS Catalina 10.15.7. This release preparation has not yet been tested on macOS. Apple Silicon and other platforms are unverified. (Sorryyyy for my oldddd system version)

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
