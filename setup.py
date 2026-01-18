"""
Setup script for building Task Timeline Planner as a macOS application
"""

from setuptools import setup

APP = ['main.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': True,
    'plist': {
        'CFBundleName': 'Task Timeline Planner',
        'CFBundleDisplayName': 'Task Timeline Planner',
        'CFBundleGetInfoString': 'Task Timeline Planner - Multi-phase task management',
        'CFBundleIdentifier': 'com.taskplanner.app',
        'CFBundleVersion': '1.1.0',
        'CFBundleShortVersionString': '1.1.0',
        'NSHumanReadableCopyright': 'Copyright © 2026',
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeName': 'Task Timeline Project',
                'CFBundleTypeRole': 'Editor',
                'CFBundleTypeExtensions': ['json'],
                'LSHandlerRank': 'Alternate',
                'LSItemContentTypes': ['public.json']
            }
        ],
        'UTExportedTypeDeclarations': [
            {
                'UTTypeIdentifier': 'com.taskplanner.project',
                'UTTypeDescription': 'Task Timeline Project',
                'UTTypeConformsTo': ['public.json'],
                'UTTypeTagSpecification': {
                    'public.filename-extension': ['json']
                }
            }
        ]
    },
    'packages': ['tkinter', 'datetime', 'pathlib', 'uuid', 'json'],
    'includes': ['config', 'models', 'managers', 'utils'],
}

setup(
    name='Task Timeline Planner',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
