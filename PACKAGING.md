---
name: Build & Packaging
about: Steps to build backend exe and create Windows installer
---

This document shows the commands to create a Windows installer for MedStore on your Windows machine.

1) Build backend executable (PyInstaller)

- Activate virtualenv and install pyinstaller and other deps:
  .\.venv\Scripts\Activate.ps1
  pip install pyinstaller reportlab

- From backend/ run:
  pyinstaller --onefile --add-data "media;media" main.py

- After success, backend/dist/main.exe will be created. Rename/copy it to backend/dist/backend.exe for our electron build.

2) Build frontend (React) for production

- cd frontend
- npm install
- npm run build

3) Package with electron-builder

- Ensure root package.json contains electron-builder config (or use the electron/build-config.json included)
- Install dev deps: npm install --save-dev electron-builder
- Copy backend/dist/backend.exe into resources as specified
- Run electron-builder:
  npx electron-builder --win --x64

Notes
- The installer will target Windows x64.
- You must have Node.js, npm, and Python + PyInstaller installed on your build machine.
