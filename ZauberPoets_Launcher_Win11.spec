# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=['J:/Dundee Extern/tools/crimson_launcher/unified_launcher', 'J:/Dundee Extern/tools/crimson_launcher'],
    binaries=[],
    datas=[('J:/Dundee Extern/tools/crimson_launcher/langs.json', '.'), ('J:/Dundee Extern/tools/crimson_launcher/unified_launcher/assets', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ZauberPoets_Launcher_Win11',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/dundee_icon.ico'],
)
