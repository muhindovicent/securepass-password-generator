# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.building.api import PYZ, EXE, COLLECT
from PyInstaller.building.build_main import Analysis
import sys
import os

block_cipher = None

# Application entry point
entry_point = "src/securepass/main.py"

# Data files to include: (source, destination)
datas = [
    ("src/securepass/data/wordlist.txt", "securepass/data"),
]

# Hidden imports needed for tkinter and the application
hiddenimports = [
    "tkinter",
    "tkinter.ttk",
    "tkinter.font",
    "secrets",
    "securepass.core.generator",
    "securepass.core.passphrase",
    "securepass.core.analyzer",
    "securepass.core.entropy",
    "securepass.core.policies",
    "securepass.core.validators",
    "securepass.services.clipboard",
    "securepass.services.settings",
    "securepass.ui.app",
    "securepass.ui.theme",
    "securepass.ui.components",
    "securepass.ui.dashboard",
    "securepass.ui.generator_view",
    "securepass.ui.passphrase_view",
    "securepass.ui.analyzer_view",
    "securepass.ui.settings_view",
    "securepass.ui.about_view",
]

a = Analysis(
    [entry_point],
    pathex=["."],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "pytest",
        "ruff",
        "setuptools",
        "pip",
        "wheel",
        "coverage",
        "htmlcov",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="SecurePass",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUI application - no console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="SecurePass",
)
