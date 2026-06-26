# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None

# 添加配置文件和源代码到打包数据
datas = [
    ('config', 'config'),  # 将 config 目录打包进去
    ('src', 'src'),        # 将 src 目录打包进去
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        # PyQt5
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        
        # psycopg2
        'psycopg2',
        'psycopg2._psycopg',
        'psycopg2.extensions',
        'psycopg2.errors',
        'psycopg2.pool',
        'psycopg2.sql',
        
        # pandas
        'pandas',
        'pandas._libs',
        'pandas._libs.tslibs',
        'pandas._libs.tslibs.timedeltas',
        'pandas._libs.tslibs.nattype',
        'pandas._libs.tslibs.np_datetime',
        'pandas._libs.tslibs.period',
        'pandas._libs.tslibs.conversion',
        'pandas._libs.tslibs.nattype',
        'pandas._libs.tslibs.offsets',
        'pandas._libs.hashtable',
        'pandas._libs.missing',
        'pandas._libs.algos',
        'pandas.core.dtypes',
        'pandas.core.dtypes.dtypes',
        
        # openpyxl
        'openpyxl',
        'openpyxl.cell',
        'openpyxl.styles',
        'openpyxl.worksheet',
        'openpyxl.workbook',
        
        # reportlab - 全部模块
        'reportlab',
        'reportlab.pdfbase',
        'reportlab.pdfbase.ttfonts',
        'reportlab.pdfbase.pdfmetrics',
        'reportlab.pdfbase.pdfdoc',
        'reportlab.platypus',
        'reportlab.platypus.flowables',
        'reportlab.platypus.paragraph',
        'reportlab.platypus.tables',
        'reportlab.platypus.doctemplate',
        'reportlab.platypus.frames',
        'reportlab.lib',
        'reportlab.lib.colors',
        'reportlab.lib.styles',
        'reportlab.lib.units',
        'reportlab.lib.pagesizes',
        'reportlab.lib.fonts',
        'reportlab.lib.enums',
        'reportlab.lib.rl_config',
        'reportlab.rl_config',
        'reportlab.pdfgen',
        'reportlab.pdfgen.canvas',
        'reportlab.pdfgen.pathinfo',
        'reportlab.pdfgen.textobject',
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
    name='PSQL报表工具',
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
    icon=None,
)
