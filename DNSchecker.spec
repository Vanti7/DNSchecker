# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['DNSchecker.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'dns.resolver',
        'dns.exception',
        'dns.rdatatype',
        'dns.rdataclass',
        'dns.rcode',
        'dns.flags',
        'dns.message',
        'dns.query',
        'dns.name',
        'dns.rdata',
        'dns.rdataset',
        'dns.rrset',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext',
        'csv',
        'threading',
        'datetime',
        'typing',
        'queue'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='DNSchecker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # False pour une app GUI sans console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Vous pouvez ajouter un fichier .ico ici si vous en avez un
    version_file=None,
)
