@echo off
setlocal
cd /d "%~dp0"
if not exist .build-venv\Scripts\python.exe (
    py -3.13 -m venv .build-venv || goto fail
)
set "PY=.build-venv\Scripts\python.exe"
"%PY%" -c "import struct,platform; assert struct.calcsize('P')==8 and platform.machine().lower() in ('amd64','x86_64'), 'Use x64 Python'" || goto fail
"%PY%" -m pip install --only-binary=:all: -r requirements-build.txt || goto fail
if exist assets\AppIcon.ico (
    "%PY%" -m PyInstaller --noconfirm --clean --windowed --onedir --name DeskPet-Glitch --icon assets\AppIcon.ico --add-data "assets\AppIcon.ico:assets" glitch.py || goto fail
) else (
    "%PY%" -m PyInstaller --noconfirm --clean --windowed --onedir --name DeskPet-Glitch glitch.py || goto fail
)
copy /y LICENSE dist\DeskPet-Glitch\LICENSE >nul || goto fail
copy /y THIRD_PARTY.md dist\DeskPet-Glitch\THIRD_PARTY.md >nul || goto fail
"%PY%" -m pip freeze > dist\DeskPet-Glitch\BUILD-DEPENDENCIES.txt
"%PY%" -c "import shutil; shutil.make_archive('dist/DeskPet-Glitch-v1.1.0-Windows-x64','zip','dist','DeskPet-Glitch')" || goto fail
echo Local test build created in dist. Verify licenses and corresponding-source obligations before redistribution.
exit /b 0
:fail
echo Build failed. See errors above.
exit /b 1
