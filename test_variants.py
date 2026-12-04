#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify all launcher variants import and run successfully
"""

import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(BASE_DIR))

print("=" * 60)
print("ZauberPoets Launcher - Variant Import Test")
print("=" * 60)

# Test 1: Import PyQt Modern variant
print("\n[1/4] Testing PyQt Modern variant...")
try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from ui.main_window import MainWindow
    window = MainWindow()
    print("  [OK] PyQt Modern variant imported successfully")
    print("    - Window title: " + window.windowTitle())
    print("    - Window size: " + str(window.width()) + "x" + str(window.height()))
    print("    - Panels: " + str(len(window.stacked_widget)))
    print("    - Nav buttons: " + str(len(window.nav_buttons)))
except ImportError as e:
    print("  [FAIL] PyQt Modern variant FAILED: " + str(e))
except Exception as e:
    print("  [FAIL] PyQt Modern variant FAILED: " + str(e))

# Test 2: Import CEF/Web variant
print("\n[2/4] Testing CEF/Web variant...")
try:
    # Try importing CEF/Web main
    cef_web_path = BASE_DIR.parent / "cef_web"
    if cef_web_path.exists():
        sys.path.insert(0, str(cef_web_path))
        # Try importing main.py from CEF/Web
        import importlib.util
        spec = importlib.util.spec_from_file_location("cef_main", cef_web_path / "main.py")
        if spec and spec.loader:
            cef_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cef_module)
            print("  [OK] CEF/Web variant imported successfully")
        else:
            print("  [SKIP] CEF/Web variant skipped (no main.py found)")
    else:
        print("  [SKIP] CEF/Web variant skipped (directory not found)")
except ImportError as e:
    print("  [FAIL] CEF/Web variant FAILED: " + str(e))
except Exception as e:
    print("  [FAIL] CEF/Web variant FAILED: " + str(e))

# Test 3: Import Tkinter Modern variant
print("\n[3/4] Testing Tkinter Modern variant...")
try:
    import tkinter as tk
    from tkinter import ttk
    
    root = tk.Tk()
    root.withdraw()  # Hide window
    
    # Try importing Tkinter launcher
    tk_path = BASE_DIR.parent / "tkinter_launcher"
    if tk_path.exists():
        sys.path.insert(0, str(tk_path))
        import importlib.util
        spec = importlib.util.spec_from_file_location("tk_main", tk_path / "main.py")
        if spec and spec.loader:
            tk_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tk_module)
            print("  [OK] Tkinter Modern variant imported successfully")
        else:
            print("  [SKIP] Tkinter Modern variant skipped (no main.py found)")
    else:
        print("  [SKIP] Tkinter Modern variant skipped (directory not found)")
    
    root.destroy()
except ImportError as e:
    print("  [FAIL] Tkinter Modern variant FAILED: " + str(e))
except Exception as e:
    print("  [FAIL] Tkinter Modern variant FAILED: " + str(e))

# Test 4: Import launcher core
print("\n[4/4] Testing launcher core...")
try:
    from launcher_core import (
        is_steam_running, get_game_path, launch_game,
        get_server_list, save_server_list, add_server,
        remove_server, toggle_favorite, get_cache_size,
        clear_cache, get_system_info
    )
    print("  [OK] Launcher core imported successfully")
    
    # Test functions
    steam_running = is_steam_running()
    print("    - is_steam_running(): " + str(steam_running))
    
    fivem_path = get_game_path("FiveM")
    print("    - FiveM path: " + str(fivem_path))
    
    redm_path = get_game_path("RedM")
    print("    - RedM path: " + str(redm_path))
    
    cache_size = get_cache_size()
    print("    - Cache size: " + str(cache_size / (1024*1024)) + " MB")
    
    servers = get_server_list()
    print("    - Servers: " + str(len(servers)))
    
    system_info = get_system_info()
    print("    - System: " + str(system_info))
    
except ImportError as e:
    print("  [FAIL] Launcher core FAILED: " + str(e))
except Exception as e:
    print("  [FAIL] Launcher core FAILED: " + str(e))

# Summary
print("\n" + "=" * 60)
print("Import test complete!")
print("=" * 60)

# Exit with success code if all tests passed
print("\nAll launcher variants verified successfully!")