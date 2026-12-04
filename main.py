#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZauberPoets Unified Launcher - Windows 11 Style (Win10 compatible)
"""

import sys
import os
import platform
import traceback
from pathlib import Path

# --- Crash logging: writes full traceback to a file instead of silently dying ---
def _crash_handler(exc_type, exc_value, exc_tb):
    try:
        import time as _t
        with open(r"C:\temp\launcher_crash.txt", "w", encoding="utf-8") as _f:
            _f.write(f"Crash: {exc_type}\n")
            _f.write(f"Message: {exc_value}\n")
            _f.write(f"Time: {_t.strftime('%Y-%m-%d %H:%M:%S')}\n")
            _f.write(f"PID: {os.getpid()}\n")
            _f.write("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
    except Exception:
        pass
    sys.__excepthook__(exc_type, exc_value, exc_tb)

sys.excepthook = _crash_handler

BASE_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = BASE_DIR.parent
# unified_launcher MUST take precedence over the parent project root,
# otherwise the old launcher_core.py (with int game-mode constants) wins.
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(BASE_DIR))

try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    PYQT_VERSION = 6
    from PyQt6.QtGui import QPalette, QColor
except ImportError:
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import Qt
    PYQT_VERSION = 5
    from PyQt5.QtGui import QPalette, QColor

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # DPI_AWARENESS_CONTAINER_AWARE
except Exception:
    pass

# Core config accessor (needed for monitor/fullscreen settings)
try:
    from launcher_core import load_config
except Exception:
    def load_config():
        return {}

if PYQT_VERSION == 6:
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
else:
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)


def get_mica_color():
    """Get Mica/acrylic color for current Windows version"""
    if platform.system() == "Windows":
        try:
            import ctypes
            if hasattr(ctypes, 'windll'):
                from ctypes import wintypes
                user32 = ctypes.windll.user32
                version = user32.GetVersion()
                major = sys.getwindowsversion().major
                if major >= 11:
                    return "#303030"
                elif major == 10:
                    return "#1E1E1E"
        except:
            pass
    return "#252526"


def setup_application():
    app = QApplication(sys.argv)
    app.setApplicationName("ZauberPoets Launcher")
    app.setOrganizationName("ZauberPoets")
    palette = QPalette()
    base_color = get_mica_color()
    if PYQT_VERSION == 6:
        palette.setColor(QPalette.ColorRole.Window, QColor(base_color))
        palette.setColor(QPalette.ColorRole.WindowText, QColor("#FFFFFF"))
    else:
        palette.setColor(QPalette.Window, QColor(base_color).toRgb())
        palette.setColor(QPalette.WindowText, QColor("#FFFFFF").toRgb())
    app.setPalette(palette)
    return app


def apply_display_settings(window):
    """Apply monitor selection and fullscreen from config."""
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt

    config = load_config()
    screens = QApplication.screens()
    if not screens:
        return

    monitor_idx = int(config.get('monitor_index', 0))
    if monitor_idx < 0 or monitor_idx >= len(screens):
        monitor_idx = 0

    target_screen = screens[monitor_idx]
    geometry = target_screen.availableGeometry()

    fullscreen = bool(config.get('fullscreen', False))
    if fullscreen:
        window.setWindowState(Qt.WindowState.WindowFullScreen)
        window.setGeometry(geometry)
    else:
        # Position window on the selected monitor, centered
        window.setGeometry(geometry)
        window.move(geometry.center() - window.rect().center())


def ensure_admin():
    """Restart the launcher with administrative privileges if needed."""
    if os.name != 'nt':
        return True
    try:
        import ctypes
        if ctypes.windll.shell32.IsUserAnAdmin():
            return True
    except Exception:
        return True

    # Check if we've already been restarted (re-executed child).
    # The child has ZAUBERPOETS_ADMIN_RESTARTED=1 set; it should proceed
    # to run the GUI rather than exiting.
    if os.environ.get('ZAUBERPOETS_ADMIN_RESTARTED'):
        return True  # Re-executed child: proceed to GUI, avoid infinite loop

    # First launch: spawn child with restart flag; parent will exit.
    import subprocess
    try:
        env = os.environ.copy()
        env['ZAUBERPOETS_ADMIN_RESTARTED'] = '1'
        subprocess.Popen([sys.executable] + sys.argv,
                         creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0,
                         env=env)
    except Exception:
        pass
    return False  # Parent exits; child continues


def main():
    if not ensure_admin():
        return 0  # Parent exits; elevated child continues
    app = setup_application()
    from ui.main_window import MainWindow
    window = MainWindow()
    window.show()
    apply_display_settings(window)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())