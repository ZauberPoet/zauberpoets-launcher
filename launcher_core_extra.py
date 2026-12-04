#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extra Core functions not in the .pyc bundle.
Used by unified_launcher UI.
"""

import platform
import sys
import os
import ctypes
from pathlib import Path


def get_system_info(log_callback=None):
    """Return detailed system information for bug reports."""
    info = {}
    try:
        info['os'] = platform.system()
        info['os_version'] = platform.version()
        info['architecture'] = platform.machine()
        info['python_version'] = platform.python_version()
        info['platform'] = platform.platform()

        # Windows-specific
        if info['os'] == 'Windows':
            try:
                win_ver = sys.getwindowsversion()
                info['windows_build'] = f"{win_ver.major}.{win_ver.minor}.{win_ver.build}"
            except Exception:
                pass

            # Admin status
            try:
                info['is_admin'] = bool(ctypes.windll.shell32.IsUserAnAdmin())
            except Exception:
                info['is_admin'] = False

        # Paths
        info['launcher_dir'] = str(Path(sys.executable).parent)
        info['appdata'] = os.environ.get('APPDATA', '')
        info['localappdata'] = os.environ.get('LOCALAPPDATA', '')

    except Exception as e:
        info['error'] = str(e)
    return info


def set_log_callback(cb):
    """Compatibility: log callback bridge (no-op, handled by LogPanel bridge)."""
    return None