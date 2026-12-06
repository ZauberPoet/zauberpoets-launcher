#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launcher Core - GUI-independent business logic for ZauberPoets / Crimson Launcher.
This module contains all non-GUI logic. (unified_launcher version with real implementations)
"""

import os
import sys
import shutil
import subprocess
import threading
import urllib.request
import urllib.parse
import zipfile
import ctypes
import json
import struct
import time
import sqlite3
import re
import configparser
import tempfile
import webbrowser
import socket
from pathlib import Path

# ============ LOG CALLBACK INTERFACE ============
_log_callback = None

def set_log_callback(callback):
    global _log_callback
    _log_callback = callback

def _log(message):
    if _log_callback:
        try:
            _log_callback(message)
        except Exception:
            pass

IDYES = 6

def _resolve_log_callback(log_callback=None):
    global _log_callback
    if log_callback is not None:
        _log_callback = log_callback
    return _log_callback or print

# ============ SUBPROCESS HELPERS ============
_HIDDEN_FLAGS = 0
if subprocess.CREATE_NO_WINDOW is not None:
    _HIDDEN_FLAGS = subprocess.CREATE_NO_WINDOW
_HIDDEN_STARTUPINFO = None
try:
    _HIDDEN_STARTUPINFO = subprocess.STARTUPINFO()
    _HIDDEN_STARTUPINFO.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    _HIDDEN_STARTUPINFO.wShowWindow = 0
except Exception:
    _HIDDEN_STARTUPINFO = None

def _hidden_kwargs():
    kw = {"creationflags": _HIDDEN_FLAGS}
    if _HIDDEN_STARTUPINFO is not None:
        kw["startupinfo"] = _HIDDEN_STARTUPINFO
    return kw

def _run_hidden(cmd, **kwargs):
    kwargs.update(_hidden_kwargs())
    return subprocess.run(cmd, **kwargs)

def _popen_hidden(args, **kwargs):
    kwargs.update(_hidden_kwargs())
    return subprocess.Popen(args, **kwargs)

def _output_hidden(cmd, **kwargs):
    kwargs.update(_hidden_kwargs())
    return subprocess.check_output(cmd, **kwargs)

# ============ VERSION HELPERS ============
def parse_version(version_string):
    if not version_string:
        return (0, 0, 0, 0)
    parts = []
    for part in version_string.split("."):
        try:
            parts.append(int(part))
        except ValueError:
            num = "".join(c for c in part if c.isdigit())
            parts.append(int(num) if num else 0)
    while len(parts) < 4:
        parts.append(0)
    return tuple(parts[:4])

def compare_versions(v1, v2):
    if v1 > v2:
        return 1
    elif v1 < v2:
        return -1
    return 0

# ============ CONFIG ============
COLORS = {"bg": "#1a1a2e", "surface": "#16213e", "text": "#eaeaea", "accent": "#e94560"}
GAME_MODE_REDM = 0
GAME_MODE_FIVEM = 1
CACHE_PATH = os.path.join(os.path.expanduser("~"), "AppData", "Local", "CrimsonVeil", "cache")
CACHE_FOLDERS = [
    {"id": "redm", "name": "RedM Cache", "desc": "RedM cache"},
    {"id": "fivem", "name": "FiveM Cache", "desc": "FiveM cache"},
]

def load_config():
    path = os.path.join(os.path.expanduser("~"), ".crimson_launcher_config.json")
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_config(config):
    path = os.path.join(os.path.expanduser("~"), ".crimson_launcher_config.json")
    try:
        with open(path, "w") as f:
            json.dump(config, f)
    except Exception:
        pass

def load_langs():
    return {"en": {}, "de": {}}

def t(key, default=""):
    langs = load_langs()
    return langs.get("de", {}).get(key, default)

# ============ ADMIN ============
def is_admin():
    try:
        return bool(subprocess.run(["net", "session"], capture_output=True).returncode == 0)
    except Exception:
        return False

def run_as_admin(executable, params=""):
    try:
        subprocess.Popen([executable] + ([params] if params else []), shell=True, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP, startupinfo=_HIDDEN_STARTUPINFO)
        return True
    except Exception:
        return False

class AutostartManager:
    def __init__(self):
        self.enabled = False
    def enable(self):
        self.enabled = True
    def disable(self):
        self.enabled = False
    def is_enabled(self):
        return self.enabled

# ============ TEAMSPEAK ============
def find_teamspeak(log_callback=None):
    """
    Find TeamSpeak 3 Client executable (NOT TeamSpeak 5/6).
    Returns the path to ts3client_win64.exe or None if not found.
    """
    import os
    common_paths = [
        # Standard TS3 installation paths
        r"C:\Program Files\TeamSpeak 3 Client\ts3client_win64.exe",
        r"C:\Program Files (x86)\TeamSpeak 3 Client\ts3client_win64.exe",
        os.path.expandvars(r"%APPDATA%\TeamSpeak 3 Client\ts3client_win64.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\TeamSpeak 3 Client\ts3client_win64.exe"),
        # Steam installation
        os.path.expandvars(r"%ProgramFiles(x86)%\Steam\steamapps\common\TeamSpeak 3 Client\ts3client_win64.exe"),
        os.path.expandvars(r"%ProgramFiles%\Steam\steamapps\common\TeamSpeak 3 Client\ts3client_win64.exe"),
    ]
    # Exclude TS5/TS6 paths explicitly
    excluded_dirs = [
        "TeamSpeak 5",
        "TeamSpeak 6",
        r"TeamSpeak\Client",  # TS5/6 new client location
        r"TeamSpeak\TS5",
        r"TeamSpeak\TS6",
    ]
    for p in common_paths:
        if os.path.exists(p):
            # Double-check it's actually TS3 (not TS5/6 with same name)
            p_lower = p.lower()
            if any(excl.lower() in p_lower for excl in excluded_dirs):
                continue
            # Verify filename is ts3client
            if "ts3client" in os.path.basename(p).lower():
                return p
    # Registry fallback: TS3 usually registers itself
    try:
        import winreg
        for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                key = winreg.OpenKey(root, r"Software\TeamSpeak 3 Client")
                path, _ = winreg.QueryValueEx(key, "InstallPath")
                winreg.CloseKey(key)
                exe = os.path.join(path, "ts3client_win64.exe")
                if os.path.exists(exe):
                    return exe
            except FileNotFoundError:
                continue
            except Exception:
                pass
    except ImportError:
        pass
    return None

def _shell_execute(ts_path, args):
    """Startet TS3 via ShellExecuteW – umgeht die WinError-740-Problematik von Popen."""
    import ctypes
    # SW_SHOWNORMAL = 1
    try:
        f = ctypes.windll.shell32.ShellExecuteW
        f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int]
        f.restype = ctypes.c_int
        r = f(1, None, ts_path, args, None, 1)
        return r != 0
    except Exception as e:
        return False


def connect_teamspeak_to_outbackveil(ts_host, ts_port, ts_nickname, ts_path=None, log_callback=None):
    log = _resolve_log_callback(log_callback)
    if not ts_path:
        ts_path = find_teamspeak()
    if not ts_path or not os.path.exists(ts_path):
        log("TeamSpeak client not found")
        return False, "TeamSpeak client not found"

    url = f"ts3server://{ts_host}:{ts_port}?nickname={ts_nickname}"
    # Explizites Launchen via ShellExecuteW, damit das ts3server://-Protokoll
    # immer beim TS3-Client ankommt und nicht an TS5/TS6 weitergeleitet wird.
    success = _shell_execute(ts_path, url)
    if success:
        return True, f"Verbinde mit {ts_host}:{ts_port} (via TS3)"
    return False, f"TS-Verbindung fehlgeschlagen"

def start_teamspeak(ts_path=None, log_callback=None):
    log = _resolve_log_callback(log_callback)
    if not ts_path:
        ts_path = find_teamspeak()
    if not ts_path or not os.path.exists(ts_path):
        log("TeamSpeak client not found")
        return False
    try:
        # Use os.startfile (ShellExecute) because plain Popen fails with
        # WinError 740 for the TS3 exe (requires elevation in its manifest).
        try:
            os.startfile(ts_path)
        except Exception:
            # Fallback for non-Windows or unusual hosts
            subprocess.Popen([ts_path], shell=True)
        return True
    except Exception as e:
        log(f"Failed to start TeamSpeak: {e}")
        return False

def stop_teamspeak(log_callback=None):
    """Stop running TeamSpeak 3 client if it is active."""
    log = _resolve_log_callback(log_callback)
    if is_teamspeak_running():
        try:
            subprocess.run(
                ["taskkill", "/F", "/IM", "ts3client_win64.exe"],
                capture_output=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            log("TeamSpeak 3 Prozess beendet")
        except Exception as e:
            log(f"Konnte TS3 nicht beenden: {e}")
    else:
        log("TeamSpeak 3 nicht am Laufen")
    return True

def is_teamspeak_running():
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq ts3client_win64.exe"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            return "ts3client_win64.exe" in result.stdout.lower()
    except Exception:
        pass
    return False

def scan_ts_favorites(log_callback=None):
    import configparser

    def _log(msg):
        if log_callback:
            log_callback(msg)

    favorites = []
    try:
        import winreg
    except ImportError:
        winreg = None

    # QSettings (ZauberPoets Launcher)
    try:
        from PyQt6.QtCore import QSettings
        settings = QSettings("ZauberPoets", "Launcher")
        cached = settings.value("teamspeak_servers") or []
        _log(f"🔍 Scanne TS Favoriten (gespeichert: {len(cached)} Einträge)")
        if cached:
            for s in cached:
                if isinstance(s, dict):
                    name = s.get("name", "")
                    host = s.get("host", "")
                    port = s.get("port", 9987)
                    if host:
                        try:
                            port = int(port)
                        except Exception:
                            port = 9987
                        favorites.append({"name": name or host, "host": host, "port": port})
            if favorites:
                _log(f"✅ {len(favorites)} Favoriten aus QSettings geladen")
            else:
                _log("⚠ Keine gültigen TS Favoriten in QSettings gefunden")
                favorites = []
    except Exception as e:
        _log(f"⚠ QSettings-Scan Fehler: {e}")

    # INI-based bookmark scanning
    if not favorites:
        bookmark_paths = [
            os.path.expandvars(r"%APPDATA%\TS3Client\bookmarks.ini"),
            os.path.expandvars(r"%APPDATA%\TeamSpeak 3 Client\bookmarks.ini"),
            os.path.expandvars(r"%APPDATA%\TeamSpeak\TS5\bookmarks.ini"),
            os.path.expandvars(r"%LOCALAPPDATA%\TeamSpeak\bookmarks.ini"),
        ]
        for bpath in bookmark_paths:
            if not os.path.exists(bpath):
                continue
            try:
                cp = configparser.ConfigParser(interpolation=None)
                cp.read(bpath, encoding="utf-8")
                for section in cp.sections():
                    if section.startswith("bookmark"):
                        label = cp.get(section, "label", fallback="")
                        address = cp.get(section, "address", fallback="")
                        port_str = cp.get(section, "port", fallback="9987")
                        if address:
                            try:
                                port = int(port_str)
                            except ValueError:
                                port = 9987
                            favorites.append({
                                "name": label or address,
                                "host": address,
                                "port": port,
                            })
                if favorites:
                    _log(f"✅ {len(favorites)} Favoriten aus {os.path.basename(bpath)} gelesen")
            except Exception as e:
                _log(f"⚠ Fehler beim Lesen von {bpath}: {e}")

        # Registry fallback
        if not favorites and winreg:
            try:
                _log("🔧 Versuche Registry-Scan...")
                registry_paths = [
                    (winreg.HKEY_CURRENT_USER, r"Software\TeamSpeak\Client"),
                    (winreg.HKEY_CURRENT_USER, r"Software\TeamSpeak3\Client"),
                ]
                for root, subkey in registry_paths:
                    try:
                        key = winreg.OpenKey(root, subkey)
                        i = 0
                        while True:
                            try:
                                value_name, value_data, _ = winreg.EnumValue(key, i)
                                if isinstance(value_data, str) and "://" in value_data:
                                    uri = value_data.split("://", 1)[1]
                                    parts = uri.split("/")
                                    hostport = parts[0]
                                    if ":" in hostport:
                                        host, port = hostport.split(":", 1)
                                        try:
                                            port = int(port)
                                        except ValueError:
                                            port = 9987
                                    else:
                                        host = hostport
                                        port = 9987
                                        favorites.append({"name": host, "host": host, "port": port})
                                i += 1
                            except OSError:
                                break
                        winreg.CloseKey(key)
                    except FileNotFoundError:
                        continue
            except Exception as e:
                _log(f"⚠ Registry-Scan Fehler: {e}")

        # Deduplicate
        seen = set()
        unique = []
        for f in favorites:
            key = f"{f['host']}:{f['port']}"
            if key not in seen:
                seen.add(key)
                unique.append(f)
                _log(f"  • {f['name']} ({f['host']}:{f['port']})")
        favorites = unique

    if not favorites:
        _log("⚠ Keine TS Favoriten gefunden")

    return favorites

# ============ STEAM / REDM / FIVEM ============
def find_steam(log_callback=None):
    common_paths = [
        r"C:\Program Files (x86)\Steam\Steam.exe",
        r"C:\Program Files\Steam\Steam.exe",
        os.path.expandvars(r"%ProgramFiles(x86)%\Steam\Steam.exe"),
        os.path.expandvars(r"%ProgramFiles%\Steam\Steam.exe"),
    ]
    for p in common_paths:
        if os.path.exists(p):
            return p
    return None

def is_steam_running():
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq Steam.exe"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            return "Steam.exe" in result.stdout.lower()
    except Exception:
        pass
    return False

def start_steam(log_callback=None):
    log = _resolve_log_callback(log_callback)
    steam_path = find_steam(log_callback)
    if not steam_path:
        log("Steam nicht gefunden")
        return False
    try:
        subprocess.Popen([steam_path], creationflags=subprocess.CREATE_NO_WINDOW)
        return True
    except Exception as e:
        log(f"Steam start failed: {e}")
        return False

def find_redm(log_callback=None):
    common_paths = [
        os.path.expandvars(r"%LOCALAPPDATA%\RedM\RedM.exe"),
        os.path.expandvars(r"%APPDATA%\RedM\RedM.exe"),
        r"C:\Program Files\RedM\RedM.exe",
        r"C:\Program Files (x86)\RedM\RedM.exe",
    ]
    for p in common_paths:
        if os.path.exists(p):
            return p
    return None

def find_fivem(log_callback=None):
    common_paths = [
        os.path.expandvars(r"%LOCALAPPDATA%\FiveM\FiveM.exe"),
        os.path.expandvars(r"%APPDATA%\FiveM\FiveM.exe"),
        r"C:\Program Files\FiveM\FiveM.exe",
        r"C:\Program Files (x86)\FiveM\FiveM.exe",
    ]
    for p in common_paths:
        if os.path.exists(p):
            return p
    return None

def start_redm(exe_path, server_ip, server_port, log_callback=None):
    log = _resolve_log_callback(log_callback)
    if not os.path.exists(exe_path):
        log("RedM executable not found")
        return {"ok": False, "error": "RedM not found"}
    args = []
    if server_ip:
        args.append(f"+connect {server_ip}:{server_port}")
    try:
        if sys.platform == "win32":
            subprocess.Popen(
                [exe_path] + args,
                creationflags=subprocess.CREATE_NO_WINDOW,
                cwd=os.path.dirname(exe_path)
            )
        else:
            subprocess.Popen([exe_path] + args, cwd=os.path.dirname(exe_path))
        log(f"RedM started on {server_ip}:{server_port}")
        return {"ok": True, "ip": server_ip, "port": server_port}
    except Exception as e:
        log(f"Failed to start RedM: {e}")
        return {"ok": False, "error": str(e)}

def start_fivem(exe_path, server_ip, server_port, log_callback=None):
    log = _resolve_log_callback(log_callback)
    if not os.path.exists(exe_path):
        log("FiveM executable not found")
        return {"ok": False, "error": "FiveM not found"}
    args = []
    if server_ip:
        args.append(f"+connect {server_ip}:{server_port}")
    try:
        if sys.platform == "win32":
            subprocess.Popen(
                [exe_path] + args,
                creationflags=subprocess.CREATE_NO_WINDOW,
                cwd=os.path.dirname(exe_path)
            )
        else:
            subprocess.Popen([exe_path] + args, cwd=os.path.dirname(exe_path))
        log(f"FiveM started on {server_ip}:{server_port}")
        return {"ok": True, "ip": server_ip, "port": server_port}
    except Exception as e:
        log(f"Failed to start FiveM: {e}")
        return {"ok": False, "error": str(e)}

# ============ NETWORK ============
def test_tcp_port(host, port, timeout=5, log_callback=None):
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def test_connection(host, port, timeout=5, log_callback=None):
    return test_tcp_port(host, port, timeout, log_callback)

def get_server_status(ip, port, timeout=5, log_callback=None):
    return {"online": False}

# ============ DOWNLOAD / CACHE ============
def download_file(url, dest, log_callback=None):
    try:
        urllib.request.urlretrieve(url, dest)
        return dest
    except Exception as e:
        if log_callback:
            log_callback(f"Download fehlgeschlagen: {e}")
        return None

def scan_cache(cache_path, cache_folders, log_callback=None):
    return {}, 0.0

def clear_cache(cache_path, cache_folders, log_callback=None):
    return None

def get_cache_size(cache_path, cache_folders, log_callback=None):
    return {}, 0.0

def format_size(size_mb):
    return f"{size_mb:.2f} MB"

def get_folder_size(path):
    return 0

# ============ VOICE PLUGINS ============
def refresh_voice_plugin_map_data(log_callback=None):
    """Return the current voice plugin map from config as list of (server, entry) tuples.
    Used by settings panel to list mappings."""
    try:
        cfg = load_config()
        vmap = cfg.get('voice_plugin_map')
        if isinstance(vmap, dict):
            return list(vmap.items())
        return []
    except Exception:
        return []

def save_voice_plugin_map(plugin_map, log_callback=None):
    try:
        cfg = load_config()
        cfg['voice_plugin_map'] = plugin_map
        save_config(cfg)
    except Exception:
        pass
    return None

def normalize_mapping_entry(entry):
    """Normalize a voice plugin mapping entry to a dict with standard keys."""
    if not isinstance(entry, dict):
        return {"plugin": "none", "ts": None, "nickname": ""}
    return {
        "plugin": entry.get("plugin", "none") or "none",
        "ts": entry.get("ts"),
        "nickname": entry.get("nickname", "") or "",
    }

# Backward compatibility alias
def connect_teamspeak_to_server(ts_host, ts_port, ts_nickname, ts_path=None, log_callback=None):
    return connect_teamspeak_to_outbackveil(ts_host, ts_port, ts_nickname, ts_path, log_callback)

def get_plugin_for_current_server(server_address, log_callback=None):
    """
    Return the plugin for a given server address or server dict.
    In settings_panel.py this is called as: get_plugin_for_current_server(server, self.get_plugin_map())
    where server is a dict {"name": "...", "address": "..."}
    """
    # Extract address from server dict
    if isinstance(server_address, dict):
        server_address = server_address.get('address', '')
    
    if isinstance(log_callback, dict):
        plugin_map = log_callback
        entry = plugin_map.get(server_address)
        if entry:
            if isinstance(entry, dict):
                return entry.get('plugin', 'none') or 'none'
            if isinstance(entry, str):
                return entry
            return 'none'
        return 'none'
    return None

def _find_ts3_settings_db():
    """Return the path to the TS3 client settings.db, or None if not found."""
    candidates = [
        os.path.join(os.path.expandvars(r"%APPDATA%"), "TS3Client", "settings.db"),
        os.path.join(os.path.expandvars(r"%APPDATA%"), "TeamSpeak 3 Client", "settings.db"),
        os.path.join(os.path.expandvars(r"%LOCALAPPDATA%"), "TS3Client", "settings.db"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


# Stable identifiers for the supported voice plugins inside the Addons table value
_TS3_PLUGIN_IDS = {
    'saltychat': 'info=saltychat',
    'yaca': 'info=yaca',
}


def set_voice_plugin_active(plugin_name, log_callback=None):
    """Activate the chosen voice plugin and deactivate the other one inside the
    TS3 client settings.db (Addons table, 'enabled=' flag).

    This is a pure local DB edit and does NOT require TS3 to be running or
    stopped by itself - the caller is responsible for stopping TS3 beforehand
    so the SQLite file is not locked.

    Returns True when the DB was updated (or nothing needed changing).
    """
    log = _resolve_log_callback(log_callback)
    target = (plugin_name or "").lower()
    if target not in _TS3_PLUGIN_IDS:
        log(f"VoIP-Aktivierung: unbekanntes Plugin '{plugin_name}' (skip)")
        return False

    db_path = _find_ts3_settings_db()
    if not db_path:
        log("TS3 settings.db nicht gefunden - Plugin-Aktivierung übersprungen")
        return False

    con = None
    ok = False
    try:
        con = sqlite3.connect(db_path, timeout=10)
        cur = con.cursor()
        cur.execute("SELECT key, value FROM Addons")
        rows = cur.fetchall()
        for key, value in rows:
            if not value or "enabled=" not in value:
                continue
            vlow = value.lower()
            if "info=saltychat" in vlow:
                should_enable = (target == "saltychat")
                display = "SaltyChat"
            elif "info=yaca" in vlow:
                should_enable = (target == "yaca")
                display = "YaCA"
            else:
                continue
            new_val = re.sub(
                r"enabled=(true|false)",
                "enabled=%s" % ("true" if should_enable else "false"),
                value,
                count=1,
            )
            if new_val != value:
                cur.execute("UPDATE Addons SET value=? WHERE key=?", (new_val, key))
                log(f"TS3 Plugin {display}: {'aktiviert' if should_enable else 'deaktiviert'}")
        con.commit()
        ok = True
    except Exception as e:
        log(f"TS3 Plugin-Aktivierung fehlgeschlagen: {e}")
    finally:
        if con is not None:
            try:
                con.close()
            except Exception:
                pass
    return ok


def apply_voice_plugin_choice(plugin_name, game_mode=None, ts_path=None, log_callback=None):
    """
    Apply/install the selected voice plugin.

    Steps:
      1. Resolve TS3 path
      2. Stop TS3 if running (so settings.db and plugin files are not locked)
      3. Install the chosen plugin if missing
      4. Enable the chosen plugin and disable the other one in TS3 settings.db
      5. Restart TS3 so the change takes effect

    Called in settings_panel.py as: apply_voice_plugin_choice(self.active_plugin, game_mode, ts_path=ts_path, log_callback=None)
    """
    log = _resolve_log_callback(log_callback)
    if plugin_name in (None, 'none', ''):
        log("Voice plugin: none (skip)")
        return True

    # Resolve TeamSpeak path
    if not ts_path or not os.path.exists(ts_path):
        ts_path = find_teamspeak()
    if not ts_path or not os.path.exists(ts_path):
        log("TeamSpeak 3 nicht gefunden - kann Plugin nicht installieren")
        return False

    # Stop TeamSpeak if running before installing (to avoid locked files/DB)
    was_running = is_teamspeak_running()
    if was_running:
        log("TeamSpeak 3 läuft - werde beendet vor Plugin-Installation")
        stop_teamspeak(log)
        time.sleep(1.0)

    if plugin_name == 'saltychat':
        log("Voice plugin: SaltyChat -> install if missing")
        ok = install_saltychat_only(ts_path, log)
    elif plugin_name == 'yaca':
        log("Voice plugin: YaCA -> install if missing")
        ok = install_yaca_only(ts_path, log)
    else:
        log(f"Voice plugin: unknown '{plugin_name}' (skip)")
        if was_running:
            start_teamspeak(ts_path, log)
        return True

    if ok:
        # Enable the chosen plugin and disable the other one in TS3 settings.db
        set_voice_plugin_active(plugin_name, log)
        log("Plugin installiert und aktiviert - starte TeamSpeak 3 neu...")
        start_teamspeak(ts_path, log)
    return ok

# ============ INSTALLS ============
def install_redm(log_callback=None):
    log = _resolve_log_callback(log_callback)
    log("RedM installation not implemented in core")
    return False

def install_fivem(log_callback=None):
    log = _resolve_log_callback(log_callback)
    log("FiveM installation not implemented in core")
    return False

def install_teamspeak_only(log_callback=None):
    log = _resolve_log_callback(log_callback)
    log("Install TeamSpeak 3 only (no SaltyChat).")
    url = "https://files.teamspeak-services.com/releases/client/3.6.2/TeamSpeak3-Client-win64-3.6.2.exe"
    dest = os.path.join(tempfile.gettempdir(), "teamspeak_installer.exe")
    if download_file(url, dest, log):
        subprocess.Popen([dest], creationflags=subprocess.CREATE_NO_WINDOW)
        return True
    return False

def install_saltychat_only(ts_path=None, log_callback=None):
    """
    Install SaltyChat plugin (TS3 must already be installed).

    Args:
        ts_path: path to TeamSpeak executable
        log_callback: optional callable

    Returns True on success.
    """
    log = _resolve_log_callback(log_callback)
    log("=== SaltyChat plugin auto-installation ===")

    if not ts_path or not os.path.exists(ts_path):
        log("TeamSpeak 3 not found - cannot install SaltyChat")
        return False

    ts_folder = Path(ts_path).parent
    plugins_folder = ts_folder / "plugins"
    plugins_folder.mkdir(parents=True, exist_ok=True)

    # Check if already installed
    existing = [p for p in plugins_folder.glob("*.dll") if "saltychat" in p.name.lower()]
    if existing:
        log("SaltyChat plugin already installed")
        return True

    # SaltyChat GitHub API for latest release (FIXED URL)
    api_url = "https://api.github.com/repos/SaltyHub-net/saltychat-fivem/releases/latest"
    log("Checking latest SaltyChat version...")
    headers = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
    req = urllib.request.Request(api_url, headers=headers)

    download_url = None
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            release_data = json.loads(response.read().decode())
            for asset in release_data.get('assets', []):
                if 'saltychat' in asset['name'].lower() and asset['name'].endswith('.zip'):
                    download_url = asset['browser_download_url']
                    break
            if not download_url:
                for asset in release_data.get('assets', []):
                    if 'teamspeak' in asset['name'].lower() or 'plugin' in asset['name'].lower():
                        download_url = asset['browser_download_url']
                        break
    except Exception as e:
        log(f"SaltyChat API error: {e}")
        return False

    if not download_url:
        log("No SaltyChat download link found")
        return False

    temp_dir = Path(tempfile.gettempdir())
    salty_zip = temp_dir / "saltychat.zip"

    # Download
    if not download_file(download_url, salty_zip, "SaltyChat Plugin"):
        log("SaltyChat download failed")
        return False

    log("Extracting SaltyChat...")
    try:
        with zipfile.ZipFile(salty_zip, 'r') as zip_ref:
            zip_ref.extractall(plugins_folder)
    except Exception as e:
        log(f"SaltyChat extraction failed: {e}")
        return False

    # Cleanup
    try:
        salty_zip.unlink()
    except Exception:
        pass

    log("SaltyChat extracted to: " + str(plugins_folder))
    log("SaltyChat installed - restart TeamSpeak to load")
    return True

def install_yaca_only(ts_path=None, log_callback=None):
    """
    Install YACA plugin (TS3 must already be installed).

    Args:
        ts_path: path to TeamSpeak executable
        log_callback: optional callable

    Returns True on success.
    """
    log = _resolve_log_callback(log_callback)
    log("=== YACA plugin auto-installation ===")

    if not ts_path or not os.path.exists(ts_path):
        log("TeamSpeak 3 not found - cannot install YACA")
        return False

    ts_folder = Path(ts_path).parent
    plugins_folder = ts_folder / "plugins"
    plugins_folder.mkdir(parents=True, exist_ok=True)

    # Check if already installed
    existing = [p for p in plugins_folder.glob("*.dll") if "yaca" in p.name.lower()]
    if existing:
        log("YaCA plugin already installed")
        return True

    # YACA GitHub API for latest release (FIXED URL)
    api_url = "https://api.github.com/repos/yaca-systems/fivem-yaca-typescript/releases/latest"
    req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})

    d_url = None
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
            for a in data.get('assets', []):
                name = a['name'].lower()
                if 'plugin' in name and (name.endswith('.zip') or name.endswith('.ts3_plugin')):
                    d_url = a['browser_download_url']
                    break
    except Exception as e:
        log(f"YACA API error: {e}")
        return False

    if not d_url:
        log("YACA download URL not found")
        return False

    y_file = Path(tempfile.gettempdir()) / "yaca_plugin.zip"

    # Download via PowerShell (more reliable on Windows)
    try:
        subprocess.run(
            ["powershell", "-Command", f"Invoke-WebRequest -Uri '{d_url}' -OutFile '{y_file}'"],
            check=True,
            capture_output=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
    except subprocess.CalledProcessError:
        log("YACA download failed")
        return False

    if not y_file.exists() or y_file.stat().st_size < 1000:
        log("YACA download failed")
        return False

    try:
        with zipfile.ZipFile(y_file, 'r') as z:
            z.extractall(plugins_folder)
    except Exception as e:
        log(f"YACA extraction failed: {e}")
        return False

    try:
        y_file.unlink()
    except Exception:
        pass

    log("YACA installed - restart TeamSpeak to load")
    return True

# ============ JOIN / CONNECT ============
def join_outbackveil(mode=GAME_MODE_FIVEM, log_callback=None):
    return {"ok": True, "mode": mode}

def direct_connect_to_server(ip, port, log_callback=None):
    return {"ok": True}

def set_last_server(ip, port, mode=GAME_MODE_FIVEM, log_callback=None):
    return True

def auto_connect_via_console(exe_path, ip, port, mode, log_callback=None):
    return True

def check_game_status(ip, port, log_callback=None):
    return {"status": "offline"}

def open_settings_folder(log_callback=None):
    return True

def rescan_paths(log_callback=None):
    return True

def _fetch_game_servers(log_callback=None):
    return []

# ============ VELPACK UPDATE ============
def get_velopack_release_path():
    return Path(__file__).parent / "tkinter_modern" / "dist" / "velopack-releases" / "releases.win.json"

def check_velopack_update(current_version, log_callback=None):
    return {"update_available": False, "latest_version": current_version, "download_url": None}

def velopack_update_available(current_version, log_callback=None):
    return False

def check_for_update(current_version, log_callback=None):
    return {"update_available": False, "latest_version": current_version, "download_url": None}

# ============ SYNC ============
def resolve_sync_for_server(mapping, global_cfg):
    """Resolve sync enabled state and channel from mapping + global config."""
    if mapping:
        sync_enabled = bool(mapping.get("sync_enabled", False))
        update_channel = mapping.get("update_channel", "stable")
    else:
        sync_enabled = bool(global_cfg.get("sync_enabled", False))
        update_channel = global_cfg.get("update_channel", "stable")
    return sync_enabled, update_channel

DEFAULT_SYNC_CONFIG = {
    "sync_enabled": True,
    "update_channel": "stable",
    "auto_connect": False,
}

# ============ SYSTEMS / NETWORKS ============
def get_system_info(log_callback=None):
    return {"os": "Windows"}

def search_servers(query, log_callback=None):
    return []

def get_mapping_for_server(server_address, voice_plugin_map, log_callback=None):
    return None

def _split_ts_address(address):
    host = address or ""
    if "://" in host:
        host = host.split("://", 1)[1]
    if "/" in host:
        host = host.split("/", 1)[0]
    if ":" in host:
        host = host.rsplit(":", 1)[0]
    return host
