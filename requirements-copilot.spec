# -*- mode: python ; coding: utf-8 -*-
# Сборка: .\.venv\Scripts\pyinstaller.exe requirements-copilot.spec --noconfirm
# Шаблоны промптов кладём внутрь exe, чтобы он работал без папки проекта.
datas = [("templates", "templates")]
pathex = ["src"]

a = Analysis(
    ["src/reqcopilot/gui.py"],
    pathex=pathex,
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest", "setuptools"],
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    name="Requirements analyzer",
    icon="assets/app.ico",
    console=False,
)
