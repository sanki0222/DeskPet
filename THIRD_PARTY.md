# Third-party dependencies / binary release checklist

Source distribution installs dependencies separately using requirements.txt. A frozen app redistributes additional components. Before publishing a binary, inventory the actual bundled versions, retain copyright and license notices, and provide the complete corresponding source and build information as required by the applicable licenses (including GPL/LGPL requirements). This checklist is not a completed compliance package.

- PyQt5 5.15.10: GPL v3 / commercial dual license. https://www.riverbankcomputing.com/software/pyqt/
- Qt runtime 5.15.2: module-specific licenses. https://www.qt.io/licensing/
- PyQt5-sip 12.20.1: inspect installed package notices and exact source release. https://pypi.org/project/PyQt5-sip/12.20.1/
- Python: PSF license and bundled components. https://www.python.org/downloads/
- PyInstaller 6.12.0: GPL with bootloader exception; inspect exact release notices. https://pyinstaller.org/

No NPC imagery, personal character library, or app icon is included, because redistribution rights for the reference character have not been confirmed.
