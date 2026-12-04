#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  ZAUBERPOETS LAUNCHER v1.3                                                   ║
║  Der Wilde Westen RP - RedM / FiveM Client Launcher                          ║
║  Stabilisierte Version (Basis v5.py)                                         ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox, font, ttk
from pathlib import Path
import threading
import urllib.request
import zipfile
import ctypes
import json
import struct
import webbrowser
from urllib.parse import urlparse
from PIL import Image, ImageTk
from google.protobuf import descriptor_pb2
from google.protobuf import descriptor
from google.protobuf import message_factory
from google.protobuf import text_format

# ═══════════════════════════════════════════════════════════════════════════════
# KONFIGURATION - TS USERNAME SPEICHERN
# ═══════════════════════════════════════════════════════════════════════════════

LAUNCHER_CONFIG_FILE = Path.home() / ".zauberpoets" / "launcher_config.json"

def load_config():
    """Lädt die Launcher Konfiguration"""
    if LAUNCHER_CONFIG_FILE.exists():
        try:
            with open(LAUNCHER_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(config):
    """Speichert die Launcher Konfiguration"""
    LAUNCHER_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LAUNCHER_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

LAUNCHER_CONFIG = load_config()
BRANDING = (LAUNCHER_CONFIG.get('branding') or {})
ICONS = (LAUNCHER_CONFIG.get('icons') or {})
SERVER_CONFIG = LAUNCHER_CONFIG.get('servers') or [{'name': 'CrimsonVeil RP', 'host': '185.45.149.40', 'port': 30120, 'info_port': 40120, 'max_players': 64}]
TS_CONFIG = LAUNCHER_CONFIG.get('teamspeak') or {'enabled': True, 'host': '185.45.149.40', 'port': 9987}
VOICE_PLUGIN_MAP = LAUNCHER_CONFIG.get('voice_plugin_map') or {}
GAME_MODE = LAUNCHER_CONFIG.get('game_mode') or 'redm'

LANGS_FILE = Path(__file__).parent / "langs.json"
LANG = (LAUNCHER_CONFIG.get('language') or 'de')

def load_langs():
    if LANGS_FILE.exists():
        try:
            with open(LANGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

LANGS = load_langs()

def t(key, default=''):
    text = default
    try:
        lang_data = LANGS.get(LANG, {})
        text = lang_data.get(key, default)
        if not text and LANG != 'de':
            text = LANGS.get('de', {}).get(key, default)
    except:
        pass
    return text or default

# ═══════════════════════════════════════════════════════════════════════════════
# ZAUBERPOETS DESIGN SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = {
    'bg_dark': '#0d0d0d',          # Tieferes Schwarz
    'bg_panel': '#141414',         # Panel Hintergrund
    'bg_card': '#1a1a1a',          # Karten Hintergrund
    'bg_hover': '#252525',         # Hover State
    'border': '#8b0000',           # Crimson Border
    'border_subtle': '#3a1a1a',    # Subtiler Border
    'crimson': '#8b0000',          # Primary Crimson
    'crimson_bright': '#a50000',   # Helleres Crimson
    'crimson_glow': '#ff1a1a',     # Glow Effect
    'text_primary': '#f0f0f0',     # Helles Weiß-Grau
    'text_secondary': '#b0b0b0',   # Sekundärer Text
    'text_muted': '#707070',       # Gedämpfter Text
    'text_light': '#ffffff',       # Reines Weiß für Title Bar
    'success': '#2d5016',          # Dunkles Grün
    'success_bright': '#4a7c23',   # Helles Grün
    'warning': '#8b4513',          # Saddle Brown
    'error': '#8b0000',            # Crimson Error
    'gold': '#8b7355',             # Gedämpftes Gold
    'accent': '#4a0000',           # Dark Accent
}

# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_folder_size(path):
    """Berechnet die Größe eines Ordners in MB"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if not os.path.islink(filepath):
                    total_size += os.path.getsize(filepath)
    except (OSError, PermissionError):
        pass
    return total_size / (1024 * 1024)

def format_size(size_mb):
    """Formatiert die Größe lesbar"""
    if size_mb >= 1024:
        return f"{size_mb / 1024:.2f} GB"
    else:
        return f"{size_mb:.2f} MB"

# ═══════════════════════════════════════════════════════════════════════════════
# CACHE LAUNCHER_CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

CACHE_PATH = Path(os.environ.get('LOCALAPPDATA', '')) / "RedM" / "RedM.app" / "data"

CACHE_FOLDERS = [
    {'id': 'cache', 'name': 'Cache', 'desc': 'Haupt-Cache (Texturen, Models)'},
    {'id': 'server-cache', 'name': 'Server-Cache', 'desc': 'Server-spezifische Daten'},
    {'id': 'server-cache-priv', 'name': 'Server-Cache-Priv', 'desc': 'Private Server-Daten'},
]

# ═══════════════════════════════════════════════════════════════════════════════
# MODERN BORDERLESS WINDOW CLASS
# ═══════════════════════════════════════════════════════════════════════════════

class ModernButton:
    """Moderner Button mit Hover-Effekten"""
    def __init__(self, parent, text, command, bg_color=None, fg_color=None, 
                 hover_bg=None, font_size=11, height=40, width=None):
        self.bg = bg_color or COLORS['crimson']
        self.fg = fg_color or COLORS['text_primary']
        self.hover_bg = hover_bg or COLORS['crimson_bright']
        self.normal_bg = self.bg
        
        self.frame = tk.Frame(parent, bg=COLORS['border_subtle'], bd=1)
        
        self.canvas = tk.Canvas(
            self.frame, 
            bg=self.bg,
            highlightthickness=0,
            height=height,
            width=width
        )
        self.canvas.pack(fill=tk.X, expand=True, padx=1, pady=1)
        
        self.text_id = self.canvas.create_text(
            width//2 if width else 150,
            height//2,
            text=text,
            fill=self.fg,
            font=('Arial', font_size, 'bold'),
            anchor='center'
        )
        
        self.canvas.bind('<Enter>', self.on_enter)
        self.canvas.bind('<Leave>', self.on_leave)
        self.canvas.bind('<Button-1>', lambda e: command())
        self.canvas.bind('<Motion>', lambda e: self.canvas.config(cursor='hand2'))
    
    def on_enter(self, event):
        self.canvas.config(bg=self.hover_bg)
    
    def on_leave(self, event):
        self.canvas.config(bg=self.normal_bg)
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

# ═══════════════════════════════════════════════════════════════════════════════
# TOOLTIP FÜR HOVER-TEXT
# ═══════════════════════════════════════════════════════════════════════════════

class ToolTip:
    """Tooltip für Hover-Text"""
    def __init__(self, widget, text_or_key, default=''):
        self.widget = widget
        self.text_or_key = text_or_key
        self.default = default
        self.tooltip = None
        self.widget.bind('<Enter>', self.show)
        self.widget.bind('<Leave>', self.hide)
    
    def _resolve_text(self):
        text = self.text_or_key
        if not text:
            return self.default
        try:
            parts = text.split('.')
            value = LANGS
            for part in parts:
                if isinstance(value, dict):
                    value = value.get(part)
                else:
                    value = None
                    break
            if value:
                return str(value)
        except:
            pass
        if text != self.text_or_key:
            return self.default
        return text or self.default
    
    def show(self, event=None):
        x, y, _, _ = self.widget.bbox('insert')
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(
            self.tooltip,
            text=self._resolve_text(),
            bg='#333333',
            fg='#ffffff',
            font=('Arial', 9),
            relief=tk.SOLID,
            bd=1
        )
        label.pack()
    
    def hide(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

# ═══════════════════════════════════════════════════════════════════════════════
# AUTOSTART MANAGER (Neu in v3)
# ═══════════════════════════════════════════════════════════════════════════════

class AutostartManager:
    """Verwaltet Windows Autostart Einträge"""
    
    REGISTRY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "ZauberPoetsLauncher"
    
    @staticmethod
    def is_in_autostart():
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AutostartManager.REGISTRY_PATH) as key:
                try:
                    value, _ = winreg.QueryValueEx(key, AutostartManager.APP_NAME)
                    return True
                except FileNotFoundError:
                    return False
        except:
            return False
    
    @staticmethod
    def add_to_autostart(exe_path=None):
        try:
            import winreg
            if exe_path is None:
                if getattr(sys, 'frozen', False):
                    exe_path = sys.executable
                else:
                    exe_path = sys.argv[0]
            exe_path = str(Path(exe_path).resolve())
            
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AutostartManager.REGISTRY_PATH, 0, 
                               winreg.KEY_WRITE) as key:
                winreg.SetValueEx(key, AutostartManager.APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
            return True
        except:
            return False
    
    @staticmethod
    def remove_from_autostart():
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AutostartManager.REGISTRY_PATH, 0,
                               winreg.KEY_WRITE) as key:
                winreg.DeleteValue(key, AutostartManager.APP_NAME)
            return True
        except:
            return True


# ══════════════════════════════════════════════════════════════════════════════
# KITT OVERLAY WINDOW (STANDALONE)
# ══════════════════════════════════════════════════════════════════════════════

class KittOverlay(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.attributes('-alpha', 0.95)
        self.configure(bg=COLORS['bg_dark'])
        
        # Größe und Position (unten mittig)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        width = 450
        height = 60
        x = (screen_width - width) // 2
        y = screen_height - height - 80
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Border
        self.frame = tk.Frame(self, bg=COLORS['bg_dark'], bd=1, relief=tk.SOLID, highlightbackground=COLORS['crimson'], highlightthickness=0)
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas für Scanner
        self.canvas = tk.Canvas(self.frame, bg=COLORS['bg_dark'], height=25, highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=20, pady=(10, 0))
        
        # Scanner Balken (12 Blöcke)
        self.blocks = []
        for i in range(12):
            x1 = 25 + (i * 32)
            b = self.canvas.create_rectangle(x1, 5, x1+22, 17, fill=COLORS['bg_card'], outline='')
            self.blocks.append(b)
            
        self.active = True
        self.step = 0
        self.direction = 1
        
        self.animate()
        
    def animate(self):
        if not self.active: return
        
        # Alle abdunkeln
        for b in self.blocks:
            self.canvas.itemconfig(b, fill=COLORS['bg_card'])
            
        # Fokus setzen
        idx = self.step
        self.canvas.itemconfig(self.blocks[idx], fill=COLORS['crimson_bright'])
        
        # Schweifeffekt
        if idx - self.direction >= 0 and idx - self.direction < 12:
            self.canvas.itemconfig(self.blocks[idx - self.direction], fill=COLORS['crimson'])
        if idx - 2*self.direction >= 0 and idx - 2*self.direction < 12:
            self.canvas.itemconfig(self.blocks[idx - 2*self.direction], fill=COLORS['border'])
            
        self.step += self.direction
        if self.step >= 11 or self.step <= 0:
            self.direction *= -1
            
        self.after(80, self.animate)
        
    def close(self):
        self.active = False
        self.destroy()

class CacheClearerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ZAUBERPOETS LAUNCHER")
        
        # CI Icon erstellen und setzen
        self.set_ci_icon()
        
        # Vernünftige Standardgröße für 1920x1080 mit flexibler Anpassung
        self.setup_adaptive_window_size()
        
        self.root.configure(bg=COLORS['bg_dark'])
        
        # Borderless Window mit Custom Title Bar
        self.root.overrideredirect(True)
        
        # Center window
        self.center_window()
        
        # Custom Title Bar
        self.create_custom_title_bar()
        
        # Status
        self.cache_sizes = {}
        self.total_size = 0
        self.redm_path = None
        self.cache_vars = {}  # Für selektive Checkboxes
        self.autostart_enabled_var = tk.BooleanVar(value=AutostartManager.is_in_autostart())
        self.leben_am_limit_var = tk.BooleanVar(value=False)
        self.auto_minimize_var = tk.BooleanVar(value=False)
        
        # TS Username laden
        self.config = load_config()
        self.ts_username_var = tk.StringVar(value=self.config.get('ts_username', ''))
        
        # Window State für Maximize/Restore
        self.is_maximized = False
        self.normal_geometry = None
        self.resizing = False
        
        # TS Tracking für Skip-Logik
        self.ts_started_by_launcher = False
        
        # Drag & Resize Daten
        self.drag_data = {"x": 0, "y": 0}
        self.resize_data = {"x": 0, "y": 0, "width": 0, "height": 0}
        
        # Resize Grip hinzufügen
        self.add_resize_grip()
        
        # Build UI
        self.build_ui()
        
        # Windows Resize funktioniert automatisch
        
        # Bind window resize for responsive scaling
        self.root.bind('<Configure>', self.on_window_resize)
        
        # Initial scan
        self.scan_cache()
        
        # RedM Status Überwachung starten
        self.check_redm_status_loop()
        
        # Progress dots animation starten
        self.progress_dot_index = 0
        self.root.after(500, self.animate_progress_dots)
        
        # Launcher startet sichtbar mit ausgeklappten Panels
        self.launcher_concealed = False
    
    def set_ci_icon(self):
        """Setze echtes CI Icon für Fenster und Taskleiste"""
        try:
            # Versuche vorhandene Icon-Dateien zu laden
            icon_paths = [
                "crimson_moon.ico",
                "crimson_icon.ico",
                "zauberpoets.ico",
                str(Path(__file__).parent / "crimson_moon.ico"),
                str(Path(__file__).parent / "crimson_icon.ico"),
                str(Path(__file__).parent / "zauberpoets.ico"),
            ]
            
            icon_path = None
            for path in icon_paths:
                if os.path.exists(path):
                    icon_path = path
                    break
            
            if icon_path:
                self.root.iconbitmap(icon_path)
                print(f"Echtes Icon geladen: {icon_path}")
            else:
                # Fallback: Erstelle temporäres Icon-File
                import tempfile
                icon_size = (64, 64)
                img = Image.new('RGBA', icon_size, color=(0, 0, 0, 0))
                
                from PIL import ImageDraw
                draw = ImageDraw.Draw(img)
                
                # CI Crimson Design - Mond-ähnliches Icon
                draw.ellipse([2, 2, 62, 62], fill=(139, 0, 0, 255), outline=(255, 255, 255, 255), width=2)
                draw.ellipse([8, 8, 56, 56], fill=(20, 20, 20, 255), outline=(139, 0, 0, 255), width=1)
                
                # Speichere als temporäre ICO-Datei
                temp_ico = Path(tempfile.gettempdir()) / "zauberpoets_icon.ico"
                img.save(str(temp_ico), format='ICO', sizes=[(64, 64)])
                
                # Lade das Icon
                self.root.iconbitmap(str(temp_ico))
                print(f"Generiertes Icon geladen: {temp_ico}")
                
        except Exception as e:
            print(f"Icon Fehler: {e}")
            # Fallback auf Standard-Icon - kein Crash
    
    def create_custom_title_bar(self):
        """Erstellt schöne CI-Title Bar statt hässlichem Windows-Rahmen"""
        # Title Bar Frame
        self.title_bar = tk.Frame(self.root, bg=COLORS['crimson'], height=24)
        self.title_bar.pack(fill=tk.X, side=tk.TOP)
        self.title_bar.pack_propagate(False)
        
        # Icon und Titel
        title_left = tk.Frame(self.title_bar, bg=COLORS['crimson'])
        title_left.pack(side=tk.LEFT, fill=tk.Y)
        
        # Kleines Mond-Icon
        try:
            icon_path = "zauberpoets.ico"
            if not os.path.exists(icon_path):
                icon_path = "crimson_icon.ico"
            if os.path.exists(icon_path):
                icon_img = Image.open(icon_path)
                icon_img = icon_img.resize((20, 20), Image.Resampling.LANCZOS)
                self.title_icon = ImageTk.PhotoImage(icon_img)
                icon_label = tk.Label(title_left, image=self.title_icon, bg=COLORS['crimson'])
                icon_label.pack(side=tk.LEFT, padx=(6, 4), pady=2)
        except:
            pass
        
        # Kein Text - nur Icon
        
        # Window Controls (rechts)
        controls = tk.Frame(self.title_bar, bg=COLORS['crimson'])
        controls.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Minimize Button
        self.btn_minimize = tk.Label(
            controls, text="−", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 10, 'bold'), width=2
        )
        self.btn_minimize.pack(side=tk.LEFT, padx=1, pady=1)
        self.btn_minimize.bind('<Button-1>', lambda e: self.minimize_window())
        self.btn_minimize.bind('<Enter>', lambda e: self.btn_minimize.config(bg=COLORS['accent']))
        self.btn_minimize.bind('<Leave>', lambda e: self.btn_minimize.config(bg=COLORS['crimson']))
        
        # Maximize/Restore Button
        self.btn_maximize = tk.Label(
            controls, text="□", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 10, 'bold'), width=2
        )
        self.btn_maximize.pack(side=tk.LEFT, padx=1, pady=1)
        self.btn_maximize.bind('<Button-1>', lambda e: self.toggle_maximize())
        self.btn_maximize.bind('<Enter>', lambda e: self.btn_maximize.config(bg=COLORS['accent']))
        self.btn_maximize.bind('<Leave>', lambda e: self.btn_maximize.config(bg=COLORS['crimson']))
        
        # Close Button (rot)
        self.btn_close = tk.Label(
            controls, text="×", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 10, 'bold'), width=2
        )
        self.btn_close.pack(side=tk.LEFT, padx=(1, 6), pady=1)
        self.btn_close.bind('<Button-1>', lambda e: self.close_window())
        self.btn_close.bind('<Enter>', lambda e: self.btn_close.config(bg='#8B0000'))
        self.btn_close.bind('<Leave>', lambda e: self.btn_close.config(bg=COLORS['crimson']))
        
        # Placeholder Links - vorerst deaktiviert
        link_style = dict(bg=COLORS['bg_panel'], fg=COLORS['text_muted'], font=('Arial', 9, 'bold'), cursor='arrow')
        self.btn_web = tk.Label(controls, text="WEBSEITE", **link_style, width=10, anchor='center')
        self.btn_web.pack(side=tk.LEFT, padx=4, pady=2)
        self.btn_discord = tk.Label(controls, text="DISCORD", **link_style, width=10, anchor='center')
        self.btn_discord.pack(side=tk.LEFT, padx=4, pady=2)
        
        # Dragging für Title Bar
        self.title_bar.bind('<Button-1>', self.start_drag)
        self.title_bar.bind('<B1-Motion>', self.on_drag)
        title_left.bind('<Button-1>', self.start_drag)
        title_left.bind('<B1-Motion>', self.on_drag)
    
    def minimize_window(self):
        """Minimiert das Fenster"""
        self.root.update_idletasks()
        self.root.withdraw()
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.update_idletasks()
        self.root.overrideredirect(True)
        self.root.deiconify()
    
    def toggle_maximize(self):
        """Maximiert oder restored das Fenster"""
        self.root.update_idletasks()
        if self.is_maximized:
            # Restore
            self.root.overrideredirect(False)
            self.root.geometry(self.normal_geometry)
            self.root.overrideredirect(True)
            self.is_maximized = False
            self.btn_maximize.config(text="□")
        else:
            # Maximize
            self.normal_geometry = self.root.geometry()
            self.root.overrideredirect(False)
            self.root.state('zoomed')
            self.root.overrideredirect(True)
            self.is_maximized = True
            self.btn_maximize.config(text="❐")
        self.root.update_idletasks()
    
    def close_window(self):
        """Schließt das Fenster"""
        self.root.destroy()
    
    def save_ts_username(self):
        """Speichert den TS Username in die Konfiguration"""
        try:
            username = self.ts_username_var.get().strip()
            self.config['ts_username'] = username
            save_config(self.config)
            print(f"[LAUNCHER] TS Username gespeichert: {username}")
            # Visuelles Feedback
            if hasattr(self, 'ts_entry'):
                original_bg = self.ts_entry.cget('bg')
                self.ts_entry.config(bg=COLORS['success'])
                self.root.after(500, lambda: self.ts_entry.config(bg=original_bg))
        except Exception as e:
            print(f"[LAUNCHER] Fehler beim Speichern: {e}")
    
    def setup_adaptive_window_size(self):
        """Dynamische Fenstergröße basierend auf Bildschirmauflösung"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Proportionale Skalierung basierend auf Bildschirmgröße
        # Basis: 1920x1080 = 800x1200
        base_width = 1920
        base_height = 1080
        base_win_width = 800
        base_win_height = 1200
        
        # Skalierungsfaktor berechnen (min 0.85, max 1.3)
        width_scale = screen_width / base_width
        height_scale = screen_height / base_height
        scale = min(width_scale, height_scale)
        scale = max(0.85, min(1.3, scale))
        
        # Fenstergröße berechnen
        self.window_width = int(base_win_width * scale)
        self.window_height = int(base_win_height * scale)
        
        # Min/Max Grenzen (auch skaliert)
        self.min_width = int(700 * scale)
        self.min_height = int(900 * scale)
        self.max_width = int(1400 * scale)
        self.max_height = int(1800 * scale)
        
        # Auf kleinen Screens anpassen
        if screen_height < 800:
            self.window_height = min(self.window_height, screen_height - 100)
            self.min_height = min(self.min_height, 400)
        
        # Fenstereinstellungen
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.minsize(self.min_width, self.min_height)
        self.root.maxsize(self.max_width, self.max_height)
    
    def center_window(self):
        """Zentriert das Fenster mit flexibler Größe"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.window_width // 2)
        # Wenn zu hoch, nach oben verschieben
        y = max(0, (self.root.winfo_screenheight() // 2) - (self.window_height // 2))
        self.root.geometry(f'{self.window_width}x{self.window_height}+{x}+{y}')
    
    def start_drag(self, event):
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
    
    def on_drag(self, event):
        if not self.resizing:
            x = self.root.winfo_x() + event.x - self.drag_data["x"]
            y = self.root.winfo_y() + event.y - self.drag_data["y"]
            self.root.geometry(f"+{x}+{y}")
    
    def add_resize_grip(self):
        """Fügt Resize-Griffe an allen Seiten hinzu"""
        # Rechter Rand (Haupt-Resizer)
        self.resize_right = tk.Frame(self.root, bg=COLORS['border'], width=6)
        self.resize_right.place(relx=1.0, rely=0.5, anchor='e', relheight=1.0)
        self.resize_right.bind('<Button-1>', lambda e: self.start_resize(e, 'right'))
        self.resize_right.bind('<B1-Motion>', lambda e: self.on_resize(e, 'right'))
        self.resize_right.bind('<ButtonRelease-1>', self.stop_resize)
        self.resize_right.bind('<Enter>', lambda e: self.resize_right.config(cursor='size_we'))
        self.resize_right.bind('<Leave>', lambda e: self.resize_right.config(cursor=''))
        
        # Linker Rand
        self.resize_left = tk.Frame(self.root, bg=COLORS['border'], width=6)
        self.resize_left.place(relx=0.0, rely=0.5, anchor='w', relheight=1.0)
        self.resize_left.bind('<Button-1>', lambda e: self.start_resize(e, 'left'))
        self.resize_left.bind('<B1-Motion>', lambda e: self.on_resize(e, 'left'))
        self.resize_left.bind('<ButtonRelease-1>', self.stop_resize)
        self.resize_left.bind('<Enter>', lambda e: self.resize_left.config(cursor='size_we'))
        self.resize_left.bind('<Leave>', lambda e: self.resize_left.config(cursor=''))
        
        # Unterer Rand
        self.resize_bottom = tk.Frame(self.root, bg=COLORS['border'], height=6)
        self.resize_bottom.place(relx=0.5, rely=1.0, anchor='s', relwidth=1.0)
        self.resize_bottom.bind('<Button-1>', lambda e: self.start_resize(e, 'bottom'))
        self.resize_bottom.bind('<B1-Motion>', lambda e: self.on_resize(e, 'bottom'))
        self.resize_bottom.bind('<ButtonRelease-1>', self.stop_resize)
        self.resize_bottom.bind('<Enter>', lambda e: self.resize_bottom.config(cursor='size_ns'))
        self.resize_bottom.bind('<Leave>', lambda e: self.resize_bottom.config(cursor=''))
        
        # Untere rechte Ecke (Diagonal)
        self.resize_corner = tk.Frame(self.root, bg=COLORS['crimson'], width=10, height=10)
        self.resize_corner.place(relx=1.0, rely=1.0, anchor='se')
        self.resize_corner.bind('<Button-1>', lambda e: self.start_resize(e, 'corner'))
        self.resize_corner.bind('<B1-Motion>', lambda e: self.on_resize(e, 'corner'))
        self.resize_corner.bind('<ButtonRelease-1>', self.stop_resize)
        self.resize_corner.bind('<Enter>', lambda e: self.resize_corner.config(cursor='size_nw_se'))
        self.resize_corner.bind('<Leave>', lambda e: self.resize_corner.config(cursor=''))
    
    def start_resize(self, event, direction='corner'):
        self.resizing = True
        self.resize_direction = direction
        # Initial-Werte bei Button-Press speichern
        self.resize_data["start_x_root"] = event.x_root
        self.resize_data["start_y_root"] = event.y_root
        self.resize_data["start_x"] = self.root.winfo_x()
        self.resize_data["start_y"] = self.root.winfo_y()
        self.resize_data["width"] = self.root.winfo_width()
        self.resize_data["height"] = self.root.winfo_height()
    
    def on_resize(self, event, direction='corner'):
        if self.resizing:
            # Delta vom Startpunkt berechnen
            dx = event.x_root - self.resize_data["start_x_root"]
            dy = event.y_root - self.resize_data["start_y_root"]
            
            new_width = self.resize_data["width"]
            new_height = self.resize_data["height"]
            new_x = self.resize_data["start_x"]
            new_y = self.resize_data["start_y"]
            
            if direction == 'corner':
                # Ecke: beide Richtungen gleichzeitig!
                new_width = max(self.min_width, self.resize_data["width"] + dx)
                new_height = max(self.min_height, self.resize_data["height"] + dy)
            elif direction == 'right':
                # Rechter Rand: nur Breite ändern
                new_width = max(self.min_width, self.resize_data["width"] + dx)
            elif direction == 'left':
                # Linker Rand: Breite ändern UND Fenster verschieben
                new_width = max(self.min_width, self.resize_data["width"] - dx)
                new_x = self.resize_data["start_x"] + dx
            elif direction == 'bottom':
                # Unterer Rand: nur Höhe ändern
                new_height = max(self.min_height, self.resize_data["height"] + dy)
            
            self.root.geometry(f"{int(new_width)}x{int(new_height)}+{int(new_x)}+{int(new_y)}")
    
    def stop_resize(self, event):
        self.resizing = False
    
    def _reposition_resize_handles(self):
        """Repositioniert die Resize-Handles nach einem Resize"""
        try:
            # Rechter Rand
            self.resize_right.place(relx=1.0, rely=0.5, anchor='e', relheight=1.0)
            # Linker Rand
            self.resize_left.place(relx=0.0, rely=0.5, anchor='w', relheight=1.0)
            # Unterer Rand
            self.resize_bottom.place(relx=0.5, rely=1.0, anchor='s', relwidth=1.0)
            # Ecke
            self.resize_corner.place(relx=1.0, rely=1.0, anchor='se')
        except:
            pass
    
    def toggle_maximize(self):
        """Wechselt zwischen maximiertem und normalen Fensterzustand"""
        if not self.is_maximized:
            # Speichere aktuelle Größe
            self.normal_geometry = self.root.geometry()
            # Maximize
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            self.root.geometry(f"{screen_width}x{screen_height}+0+0")
            self.max_btn.config(text="[]", fg=COLORS['crimson_bright'])
            self.is_maximized = True
            # Resize grip ausblenden
            if hasattr(self, 'resize_grip'):
                self.resize_grip.place_forget()
        else:
            # Restore
            if self.normal_geometry:
                self.root.geometry(self.normal_geometry)
            else:
                self.setup_adaptive_window_size()
                self.center_window()
            self.max_btn.config(text="[]", fg=COLORS['text_secondary'])
            self.is_maximized = False
            # Resize grip wieder einblenden
            if hasattr(self, 'resize_grip'):
                self.resize_grip.place(relx=1.0, rely=1.0, anchor='se')
    
    def start_scroll_drag(self, event):
        """Startet das Scrollbar-Dragging"""
        self.scroll_drag_data = {"y": event.y_root, "start_pos": 0}
        try:
            canvas_height = float(self.canvas.bbox("all")[3])
            scroll_top = self.canvas.canvasy(0)
            self.scroll_drag_data["start_pos"] = (scroll_top / canvas_height) if canvas_height > 0 else 0
        except:
            pass
    
    def on_scroll_drag(self, event):
        """Führt das Scrollbar-Dragging aus"""
        if hasattr(self, 'scroll_drag_data'):
            try:
                dy = event.y_root - self.scroll_drag_data["y"]
                scrollbar_height = self.scrollbar_thumb.winfo_parent().winfo_height()
                
                # Neue Position berechnen
                new_pos = self.scroll_drag_data["start_pos"] + (dy / scrollbar_height)
                new_pos = max(0, min(1, new_pos))  # Clamp zwischen 0 und 1
                
                # Canvas scrollen
                self.canvas.yview_moveto(new_pos)
                self.update_scrollbar()
            except:
                pass
    
        
    def minimize_window(self):
        """Minimiert das Fenster normal"""
        self.root.iconify()
    
    def on_window_resize(self, event):
        """Responsive Skalierung des Inhalts bei Fenstergrößenänderung"""
        # Nur bei Hauptfenster-Änderungen reagieren
        if event.widget == self.root:
            # Fenstergröße speichern
            self.window_width = event.width
            self.window_height = event.height
            
            # Update scrollbar wenn vorhanden
            if hasattr(self, 'update_scrollbar'):
                self.root.after(50, self.update_scrollbar)
            
            # Schriftgrößen anpassen
            self.rescale_content()
    
    def rescale_content(self):
        """Einfache direkte Skalierung der Schriftgrößen"""
        try:
            # Aktuelle Fenstergröße holen
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            
            if width < 1 or height < 1:
                return
            
            # Echte proportionale Skalierung - alles bleibt lesbar!
            base_width = 550
            base_height = 950
            
            # Skalierung basierend auf Breite UND Höhe
            width_scale = width / base_width
            height_scale = height / base_height
            scale = min(width_scale, height_scale)  # Kleinere nehmen damit nichts abgeschnitten wird
            
            # Vernünftige Grenzen
            scale = max(0.6, min(2.0, scale))  # 60% bis 200%
            
            # Schriftgrößen skalieren
            title_size = max(14, int(20 * scale))
            subtitle_size = max(10, int(12 * scale))
            header_size = max(9, int(10 * scale))
            text_size = max(8, int(9 * scale))
            button_size = max(8, int(9 * scale))
            
            # ALLE UI-Elemente aktualisieren
            self._update_all_fonts(title_size, subtitle_size, header_size, text_size, button_size)
            
            # Padding und Abstände anpassen
            self._update_spacing(scale)
                
        except Exception as e:
            print(f"Scaling error: {e}")
    
    def _update_all_fonts(self, title_size, subtitle_size, header_size, text_size, button_size):
        """Aktualisiert ALLE Schriftgrößen intelligent"""
        try:
            # Titel und Subtitle
            if hasattr(self, 'title_label'):
                self.title_label.config(font=('Georgia', title_size, 'bold'))
            if hasattr(self, 'subtitle_label'):
                self.subtitle_label.config(font=('Arial', subtitle_size))
            
            # Rekursiv alle anderen Elemente
            self._update_fonts_recursive(self.root, header_size, text_size, button_size)
        except Exception as e:
            print(f"Font update error: {e}")
    
    def _update_fonts_recursive(self, widget, header_size, text_size, button_size):
        """Rekursiv Schriftgrößen aktualisieren"""
        try:
            # Labels
            if isinstance(widget, tk.Label):
                text = widget.cget("text")
                font_family = 'Arial'
                
                # Verschiedene Größen für verschiedene Texttypen
                if any(keyword in text.upper() for keyword in ['CRIMSONVEIL', 'LAUNCHER']):
                    # Titel - schon behandelt
                    pass
                elif any(keyword in text.upper() for keyword in ['CACHE', 'STATUS', 'FOLDER', 'BUTTON', 'ACTIONS']):
                    # Headers
                    widget.config(font=(font_family, header_size, 'bold'))
                else:
                    # Normaler Text
                    widget.config(font=(font_family, text_size))
            
            # Buttons
            elif isinstance(widget, tk.Button):
                widget.config(font=('Arial', button_size))
            
            # Rekursiv für Kinder
            for child in widget.winfo_children():
                self._update_fonts_recursive(child, header_size, text_size, button_size)
                
        except:
            pass
    
    def _update_spacing(self, scale):
        """Passt Abstände und Padding an"""
        try:
            # Hier könnten dynamische Abstände angepasst werden
            # Für jetzt lassen wir die statischen Abstände - sie skalieren gut
            pass
        except:
            pass
    
    def build_ui(self):
        """Erstellt die moderne Benutzeroberfläche"""
        # ═══════════════════════════════════════════════════════════════════════
        # MAIN CONTAINER WITH CI BORDER
        # ═══════════════════════════════════════════════════════════════════════
        main_container = tk.Frame(self.root, bg=COLORS['crimson'], bd=3)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        inner_container = tk.Frame(main_container, bg=COLORS['bg_dark'])
        inner_container.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # ═══════════════════════════════════════════════════════════════════════
        # KEINE CUSTOM TITLE BAR - NUR NORMALE WINDOWS CONTROLS
        # ═══════════════════════════════════════════════════════════════════════
        
        # ═══════════════════════════════════════════════════════════════════════
        # CONTENT AREA - SCROLLABLE
        # ═══════════════════════════════════════════════════════════════════════
        # Main scrollable container
        scroll_container = tk.Frame(inner_container, bg=COLORS['bg_dark'])
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=(5, 2))
        
        # Create canvas and custom scrollbar
        self.canvas = tk.Canvas(scroll_container, bg=COLORS['bg_dark'], highlightthickness=0)
        
        # Custom CrimsonVeil Scrollbar - SCHMALER und SICHTBAR
        scrollbar_frame = tk.Frame(scroll_container, bg=COLORS['bg_panel'], width=8)
        scrollbar_frame.pack(side="right", fill="y")
        scrollbar_frame.pack_propagate(False)
        
        # Scrollbar thumb - HELLER für bessere Sichtbarkeit
        self.scrollbar_thumb = tk.Frame(scrollbar_frame, bg=COLORS['crimson_bright'], width=6)
        self.scrollbar_thumb.place(relx=0.5, rely=0.0, anchor='n', relwidth=0.8)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['bg_dark'])
        
        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # WICHTIG: update_scrollbar als Methode speichern
        self.scrollbar_frame_ref = scrollbar_frame
        
        def update_scrollbar():
            try:
                # Get scroll position
                bbox = self.canvas.bbox("all")
                if not bbox:
                    return
                canvas_height = float(bbox[3])
                
                if canvas_height > 0:
                    scroll_top = self.canvas.canvasy(0)
                    visible_ratio = self.canvas.winfo_height() / canvas_height
                    thumb_height = max(30, visible_ratio * scrollbar_frame.winfo_height())
                    thumb_pos = (scroll_top / canvas_height) * scrollbar_frame.winfo_height()
                    thumb_pos = max(0, min(thumb_pos, scrollbar_frame.winfo_height() - thumb_height))
                    
                    self.scrollbar_thumb.place(relx=0.5, rely=thumb_pos, anchor='n', 
                                            relwidth=0.8, height=thumb_height)
            except Exception as e:
                print(f"Scrollbar update error: {e}")
        
        # Speichere für externen Zugriff
        self.update_scrollbar = update_scrollbar
        
        # Pack canvas
        self.canvas.pack(side="left", fill="both", expand=True)
        
        # Mouse wheel scrolling - auf Canvas UND scrollable_frame
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            update_scrollbar()
            return "break"
        
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Bind scrollbar thumb dragging - auch auf scrollbar_frame
        self.scrollbar_thumb.bind('<Button-1>', self.start_scroll_drag)
        self.scrollbar_thumb.bind('<B1-Motion>', self.on_scroll_drag)
        scrollbar_frame.bind('<Button-1>', lambda e: self.start_scroll_drag(e))
        scrollbar_frame.bind('<B1-Motion>', lambda e: self.on_scroll_drag(e))
        
        # Content frame for all UI elements
        content = self.scrollable_frame
        
        # ═══════════════════════════════════════════════════════════════════════
        # HEADER SECTION
        # ═══════════════════════════════════════════════════════════════════════
        header = tk.Frame(content, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, pady=(0, 10))
        
        # ZauberPoets Logo - Custom oder Standard
        self.logo_label = tk.Label(
            header,
            text='✦',
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 48)
        )
        self.logo_label.pack(pady=(5, 0))
        
        logo_path = BRANDING.get('logo_path')
        if not logo_path or not __import__('os').path.exists(logo_path):
            logo_path = str(Path(__file__).parent / "zauberpoets.ico")
        if logo_path and __import__('os').path.exists(logo_path):
            try:
                from PIL import Image, ImageTk
                img = Image.open(logo_path)
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
            except: pass
        
        # Decorative top line - länger wie im Screenshot
        top_line = tk.Frame(header, bg=COLORS['crimson'], height=2, width=200)
        top_line.pack(pady=(10, 5))
        
        # Main title - wie im Screenshot
        self.title_label = tk.Label(
            header,
            text="ZAUBERPOETS",
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 28, 'bold')
        )
        self.title_label.pack()
        
        # Subtitle
        self.subtitle_label = tk.Label(
            header,
            text="LAUNCHER",
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            font=('Arial', 12)
        )
        self.subtitle_label.pack()
        
        # Decorative bottom line - länger wie im Screenshot
        bottom_line = tk.Frame(header, bg=COLORS['crimson'], height=2, width=150)
        bottom_line.pack(pady=(5, 0))
        
        # Description
        desc = tk.Label(
            header,
            text="Thats not a Launcher , THIS is a Launcher!",
            bg=COLORS['bg_dark'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        desc.pack(pady=(10, 0))
        
        # Progress dots indicator
        dots_frame = tk.Frame(header, bg=COLORS['bg_dark'])
        dots_frame.pack(pady=(10, 0))
        self.progress_dots = []
        for i in range(8):
            dot = tk.Frame(dots_frame, bg=COLORS['border'], width=12, height=12)
            dot.pack(side=tk.LEFT, padx=2)
            self.progress_dots.append(dot)
        
        # ═══════════════════════════════════════════════════════════════════════
        # REDM VERSION SELECTOR
        # ═══════════════════════════════════════════════════════════════════════
        version_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        version_panel.pack(fill=tk.X, pady=(0, 15))
        
        version_header = tk.Frame(version_panel, bg=COLORS['accent'])
        version_header.pack(fill=tk.X)
        
        tk.Label(
            version_header,
            text="REDM VERSION:",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=8)
        
        version_content = tk.Frame(version_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        version_content.pack(fill=tk.X)
        
        self.redm_version_var = tk.StringVar(value="Stable")
        
        stable_btn = tk.Radiobutton(
            version_content,
            text="● Stable",
            variable=self.redm_version_var,
            value="Stable",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_primary'],
            selectcolor=COLORS['bg_card'],
            activebackground=COLORS['bg_panel'],
            activeforeground=COLORS['crimson_bright'],
            font=('Arial', 10)
        )
        stable_btn.pack(side=tk.LEFT, padx=(0, 20))
        
        unstable_btn = tk.Radiobutton(
            version_content,
            text="● Unstable",
            variable=self.redm_version_var,
            value="Unstable",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_primary'],
            selectcolor=COLORS['bg_card'],
            activebackground=COLORS['bg_panel'],
            activeforeground=COLORS['crimson_bright'],
            font=('Arial', 10)
        )
        unstable_btn.pack(side=tk.LEFT, padx=(0, 20))
        
        beta_btn = tk.Radiobutton(
            version_content,
            text="● Beta",
            variable=self.redm_version_var,
            value="Beta",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_primary'],
            selectcolor=COLORS['bg_card'],
            activebackground=COLORS['bg_panel'],
            activeforeground=COLORS['crimson_bright'],
            font=('Arial', 10)
        )
        beta_btn.pack(side=tk.LEFT)
        
        # ═══════════════════════════════════════════════════════════════════════
        # START BUTTONS
        # ═══════════════════════════════════════════════════════════════════════
        start_section = tk.Frame(content, bg=COLORS['bg_dark'])
        start_section.pack(fill=tk.X, pady=(0, 15))
        
        btn_frame = tk.Frame(start_section, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        start_text = "🎮 STARTE RP!" if GAME_MODE == 'redm' else "🎮 STARTE FIVEM!"
        self.start_btn = tk.Button(
            btn_frame,
            text=start_text,
            bg=COLORS['crimson'],
            fg=COLORS['text_light'],
            font=('Arial', 12, 'bold'),
            height=2,
            cursor='hand2',
            relief=tk.RAISED,
            bd=2,
            activebackground=COLORS['crimson_bright'],
            activeforeground=COLORS['text_light'],
            command=self.clear_cache
        )
        self.start_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        self.keep_cache_btn = tk.Button(
            btn_frame,
            text="⚡ MIT CACHE",
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 12, 'bold'),
            height=2,
            cursor='hand2',
            relief=tk.RAISED,
            bd=2,
            activebackground=COLORS['bg_hover'],
            activeforeground=COLORS['text_primary'],
            command=self.start_without_cache_clear
        )
        self.keep_cache_btn.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        
        def on_start_hover(event):
            self.start_btn.config(bg=COLORS['crimson_bright'], fg='#FFD700', relief=tk.SUNKEN)
        def on_start_leave(event):
            self.start_btn.config(bg=COLORS['crimson'], fg=COLORS['text_primary'], relief=tk.RAISED)
        self.start_btn.bind('<Enter>', on_start_hover)
        self.start_btn.bind('<Leave>', on_start_leave)
        
        def on_keep_hover(event):
            self.keep_cache_btn.config(bg=COLORS['accent'], fg=COLORS['crimson_bright'], relief=tk.SUNKEN)
        def on_keep_leave(event):
            self.keep_cache_btn.config(bg=COLORS['bg_card'], fg=COLORS['text_primary'], relief=tk.RAISED)
        self.keep_cache_btn.bind('<Enter>', on_keep_hover)
        self.keep_cache_btn.bind('<Leave>', on_keep_leave)
        
        ToolTip(self.start_btn, "tooltips.start_rp")
        ToolTip(self.keep_cache_btn, "tooltips.start_with_cache")
        
        # ═══════════════════════════════════════════════════════════════════════
        # DIREKT VERBINDEN PANEL
        # ═══════════════════════════════════════════════════════════════════════
        direct_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        direct_panel.pack(fill=tk.X, pady=(0, 15))
        
        direct_header = tk.Frame(direct_panel, bg=COLORS['accent'])
        direct_header.pack(fill=tk.X)
        
        tk.Label(
            direct_header,
            text="DIREKT ZUM SERVER VERBINDEN",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=8)
        
        direct_content = tk.Frame(direct_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        direct_content.pack(fill=tk.X)
        
        # Eingabezeile: Label + Entry + Buttons
        direct_row = tk.Frame(direct_content, bg=COLORS['bg_panel'])
        direct_row.pack(fill=tk.X)
        
        tk.Label(
            direct_row,
            text="Server (IP:Port):",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.direct_connect_var = tk.StringVar()
        self.direct_connect_entry = tk.Entry(
            direct_row,
            textvariable=self.direct_connect_var,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 10),
            relief=tk.SOLID,
            bd=1,
            highlightbackground=COLORS['border_subtle'],
            highlightcolor=COLORS['crimson'],
            highlightthickness=1
        )
        self.direct_connect_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3, padx=(0, 10))
        
        connect_btn = tk.Button(
            direct_row,
            text="Verbinden",
            command=self.direct_connect_to_server,
            bg=COLORS['crimson'],
            fg=COLORS['text_light'],
            font=('Arial', 10, 'bold'),
            relief=tk.SOLID,
            bd=1,
            cursor='hand2',
            padx=15
        )
        connect_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        open_list_btn = tk.Button(
            direct_row,
            text="Serverliste",
            command=self.open_server_list,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 10, 'bold'),
            relief=tk.SOLID,
            bd=1,
            cursor='hand2',
            padx=15
        )
        open_list_btn.pack(side=tk.RIGHT)
        
        test_btn = tk.Button(
            direct_row,
            text="🔌 Test",
            command=self.test_connection,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 9, 'bold'),
            relief=tk.SOLID,
            bd=1,
            cursor='hand2',
            padx=10
        )
        test_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # TEAMSPEAK USERNAME PANEL
        # ═══════════════════════════════════════════════════════════════════════
        ts_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        ts_panel.pack(fill=tk.X, pady=(0, 15))
        
        ts_header = tk.Frame(ts_panel, bg=COLORS['accent'])
        ts_header.pack(fill=tk.X)
        
        tk.Label(
            ts_header,
            text="TS Username",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=5)
        
        ts_content = tk.Frame(ts_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        ts_content.pack(fill=tk.X)
        
        # Horizontal: Label + Entry + Button
        ts_row = tk.Frame(ts_content, bg=COLORS['bg_panel'])
        ts_row.pack(fill=tk.X)
        
        tk.Label(
            ts_row,
            text="TS Username",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.ts_entry = tk.Entry(
            ts_row,
            textvariable=self.ts_username_var,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 10),
            relief=tk.SOLID,
            bd=1,
            width=20,
            highlightbackground=COLORS['border_subtle'],
            highlightcolor=COLORS['crimson'],
            highlightthickness=1
        )
        self.ts_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3)
        
        # Save Button - ROT wie im Screenshot
        save_btn = tk.Button(
            ts_row,
            text="Speichern",
            command=self.save_ts_username,
            bg=COLORS['crimson'],
            fg=COLORS['text_light'],
            activebackground=COLORS['crimson_bright'],
            activeforeground=COLORS['text_light'],
            font=('Arial', 9, 'bold'),
            relief=tk.SOLID,
            bd=1,
            cursor='hand2',
            padx=15
        )
        save_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # CACHE STATUS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        status_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        status_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Panel header
        panel_header = tk.Frame(status_panel, bg=COLORS['accent'])
        panel_header.pack(fill=tk.X)
        
        tk.Label(
            panel_header,
            text="CACHE STATUS",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=5)
        
        # Panel content
        panel_content = tk.Frame(status_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        panel_content.pack(fill=tk.X)
        
        # Pfade Frame
        paths_frame = tk.Frame(panel_content, bg=COLORS['bg_panel'])
        paths_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Cache Path
        cache_path_row = tk.Frame(paths_frame, bg=COLORS['bg_panel'])
        cache_path_row.pack(fill=tk.X, pady=2)
        tk.Label(cache_path_row, text="Cache:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 8), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.cache_path_label = tk.Label(cache_path_row, text=str(CACHE_PATH), bg=COLORS['bg_panel'], fg=COLORS['text_primary'], font=('Arial', 8), anchor=tk.W, wraplength=400)
        self.cache_path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Cache Path Buttons
        cache_btn_frame = tk.Frame(paths_frame, bg=COLORS['bg_panel'])
        cache_btn_frame.pack(fill=tk.X, pady=(2, 5))
        tk.Label(cache_btn_frame, text="", bg=COLORS['bg_panel'], width=10).pack(side=tk.LEFT)
        tk.Button(cache_btn_frame, text="EINSTELLUNGSORDNER", bg=COLORS['bg_card'], fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2', command=self.open_settings_folder).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(cache_btn_frame, text="PFADE NEU", bg=COLORS['bg_card'], fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2', command=self.rescan_paths).pack(side=tk.LEFT)
        
        # RedM Path
        redm_path_row = tk.Frame(paths_frame, bg=COLORS['bg_panel'])
        redm_path_row.pack(fill=tk.X, pady=2)
        tk.Label(redm_path_row, text="RedM:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 8), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.redm_path_label = tk.Label(redm_path_row, text="Suche...", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], font=('Arial', 8), anchor=tk.W, wraplength=400)
        self.redm_path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # TS Path
        ts_path_row = tk.Frame(paths_frame, bg=COLORS['bg_panel'])
        ts_path_row.pack(fill=tk.X, pady=2)
        tk.Label(ts_path_row, text="TeamSpeak:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 8), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.ts_path_label = tk.Label(ts_path_row, text="Suche...", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], font=('Arial', 8), anchor=tk.W, wraplength=400)
        self.ts_path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Cache folders mit Checkboxen
        self.cache_labels = {}
        self.cache_checkboxes = {}
        for folder_info in CACHE_FOLDERS:
            folder_id = folder_info['id']
            folder_name = folder_info['name']
            folder_desc = folder_info['desc']
            
            row = tk.Frame(panel_content, bg=COLORS['bg_panel'])
            row.pack(fill=tk.X, pady=3)
            
            # Variable für Checkbox
            self.cache_vars[folder_id] = tk.BooleanVar(value=True)
            
            # Checkbox
            checkbox_label = tk.Label(
                row,
                text="☑",
                bg=COLORS['bg_panel'],
                fg=COLORS['crimson_bright'],
                font=('Arial', 12),
                cursor='hand2',
                width=2
            )
            checkbox_label.pack(side=tk.LEFT)
            
            # Toggle Funktion
            def make_toggle(var, label):
                def toggle(event):
                    current = var.get()
                    var.set(not current)
                    if var.get():
                        label.config(text="☑", fg=COLORS['crimson_bright'])
                    else:
                        label.config(text="☐", fg=COLORS['text_muted'])
                return toggle
            
            checkbox_label.bind('<Button-1>', make_toggle(self.cache_vars[folder_id], checkbox_label))
            self.cache_checkboxes[folder_id] = checkbox_label
            
            # Info Frame
            info_frame = tk.Frame(row, bg=COLORS['bg_panel'])
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
            
            tk.Label(
                info_frame,
                text=folder_name,
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                font=('Arial', 10, 'bold'),
                anchor=tk.W
            ).pack(fill=tk.X)
            
            tk.Label(
                info_frame,
                text=f"  {folder_desc}",
                bg=COLORS['bg_panel'],
                fg=COLORS['text_muted'],
                font=('Arial', 8),
                anchor=tk.W
            ).pack(fill=tk.X)
            
            size_label = tk.Label(
                row,
                text="Scanning...",
                bg=COLORS['bg_panel'],
                fg=COLORS['text_muted'],
                font=('Courier New', 10),
                anchor=tk.E,
                width=12
            )
            size_label.pack(side=tk.RIGHT)
            
            self.cache_labels[folder_id] = size_label
        
        # Separator
        sep = tk.Frame(panel_content, bg=COLORS['border_subtle'], height=1)
        sep.pack(fill=tk.X, pady=8)
        
        # Total
        total_row = tk.Frame(panel_content, bg=COLORS['bg_panel'])
        total_row.pack(fill=tk.X)
        
        tk.Label(
            total_row,
            text="GESAMT",
            bg=COLORS['bg_panel'],
            fg=COLORS['gold'],
            font=('Arial', 11, 'bold')
        ).pack(side=tk.LEFT)
        
        self.total_label = tk.Label(
            total_row,
            text="0.00 MB",
            bg=COLORS['bg_panel'],
            fg=COLORS['gold'],
            font=('Arial', 11, 'bold')
        )
        self.total_label.pack(side=tk.RIGHT)
        
        # MANUELL Label
        manual_label = tk.Label(
            panel_content,
            text="MANUELL",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 8)
        )
        manual_label.pack(anchor=tk.W, pady=(5, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # OPTIONS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        options_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        options_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Panel header
        opt_header = tk.Frame(options_panel, bg=COLORS['accent'])
        opt_header.pack(fill=tk.X)
        
        tk.Label(
            opt_header,
            text="⚙️ OPTIONEN",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=8)
        
        toggle_opt_btn = tk.Button(
            opt_header,
            text="▼",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            bd=0,
            cursor='hand2',
            command=self.toggle_options_panel,
            font=('Arial', 8, 'bold')
        )
        toggle_opt_btn.pack(side=tk.RIGHT, padx=10)
        self.toggle_opt_btn = toggle_opt_btn
        
        # Options content
        opt_content = tk.Frame(options_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        opt_content.pack(fill=tk.X)
        self.options_content = opt_content
        
        self.auto_start_var = tk.BooleanVar(value=False)
        self.auto_steam_var = tk.BooleanVar(value=False)
        self.auto_connect_var = tk.BooleanVar(value=False)
        self.auto_ts_var = tk.BooleanVar(value=False)
        self.auto_ts_connect_var = tk.BooleanVar(value=False)
        self.auto_install_redm_var = tk.BooleanVar(value=False)
        self.auto_install_ts_var = tk.BooleanVar(value=False)
        self.auto_install_saltychat_var = tk.BooleanVar(value=False)
        self.auto_install_yaca_var = tk.BooleanVar(value=False)
        self.auto_install_fivem_var = tk.BooleanVar(value=False)
        self.auto_install_mumble_var = tk.BooleanVar(value=False)
        self.active_voice_plugin = tk.StringVar(value="none")
        self.game_mode_var = tk.StringVar(value=GAME_MODE)
        
        # Checkbox Frame
        checkbox_frame = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        checkbox_frame.pack(fill=tk.X)
        
        # Language Selector
        lang_frame = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        lang_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Label(
            lang_frame,
            text="🌐 Sprache:",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(side=tk.LEFT)
        
        self.lang_var = tk.StringVar(value=LANG)
        lang_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.lang_var,
            values=['de', 'en', 'es', 'fr', 'it', 'pt', 'pl'],
            state="readonly",
            width=8
        )
        lang_combo.pack(side=tk.LEFT, padx=(10, 0))
        lang_combo.bind('<<ComboboxSelected>>', self.change_language)
        
        # Game Mode Selector
        game_mode_frame = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        game_mode_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Label(
            game_mode_frame,
            text="🎮 Spiel-Modus:",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(anchor=tk.W)
        
        mode_btn_frame = tk.Frame(game_mode_frame, bg=COLORS['bg_panel'])
        mode_btn_frame.pack(fill=tk.X, padx=(10, 0))
        
        tk.Radiobutton(
            mode_btn_frame,
            text="🔴 RedM (Teamspeak)",
            variable=self.game_mode_var,
            value="redm",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            selectcolor=COLORS['bg_card'],
            activebackground=COLORS['bg_panel'],
            activeforeground=COLORS['text_primary'],
            font=('Arial', 10),
            command=self._on_game_mode_change
        ).pack(side=tk.LEFT, padx=(0, 15))
        
        tk.Radiobutton(
            mode_btn_frame,
            text="🎮 FiveM",
            variable=self.game_mode_var,
            value="fivem",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            selectcolor=COLORS['bg_card'],
            activebackground=COLORS['bg_panel'],
            activeforeground=COLORS['text_primary'],
            font=('Arial', 10),
            command=self._on_game_mode_change
        ).pack(side=tk.LEFT)
        
        # Voice Plugin Aktivierung
        self._voice_plugin_container = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        self._voice_plugin_container.pack(fill=tk.X, pady=(5, 0))
        
        self.refresh_voice_plugin_map()
        
        # Autostart Checkbox (Neu in v3)
        autostart_checked = "☑" if self.autostart_enabled_var.get() else "☐"
        self.checkbox_autostart_label = tk.Label(
            checkbox_frame,
            text=f"{autostart_checked} Mit Windows starten",
            bg=COLORS['bg_panel'],
            fg=COLORS['crimson_bright'] if self.autostart_enabled_var.get() else COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_autostart_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_autostart_label.bind('<Button-1>', self.toggle_autostart_checkbox)
        self.checkbox_autostart_label.bind('<Enter>', lambda e: self.checkbox_autostart_label.config(fg=COLORS['text_primary']))
        self.checkbox_autostart_label.bind('<Leave>', lambda e: self.checkbox_autostart_label.config(fg=COLORS['crimson_bright'] if self.autostart_enabled_var.get() else COLORS['text_secondary']))
        
        # Leben am Limit Checkbox
        self.checkbox_limit_label = tk.Label(
            checkbox_frame,
            text="☐ Leben am Limit",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_limit_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_limit_label.bind('<Button-1>', self.toggle_limit_checkbox)
        self.checkbox_limit_label.bind('<Enter>', lambda e: self.checkbox_limit_label.config(fg=COLORS['text_primary']))
        self.checkbox_limit_label.bind('<Leave>', lambda e: self.checkbox_limit_label.config(fg=COLORS['text_secondary'] if not self.leben_am_limit_var.get() else COLORS['success']))
        
        # Auto-Minimize Checkbox
        self.checkbox_minimize_label = tk.Label(
            checkbox_frame,
            text="☐ Launcher nach Start minimieren",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_minimize_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_minimize_label.bind('<Button-1>', self.toggle_minimize_checkbox)
        self.checkbox_minimize_label.bind('<Enter>', lambda e: self.checkbox_minimize_label.config(fg=COLORS['text_primary']))
        self.checkbox_minimize_label.bind('<Leave>', lambda e: self.checkbox_minimize_label.config(fg=COLORS['text_secondary'] if not self.auto_minimize_var.get() else COLORS['success']))
        
        # Steam Auto-Start Checkbox (ERST Steam, dann RedM!)
        self.checkbox_steam_label = tk.Label(
            checkbox_frame,
            text="☐ Steam automatisch starten (vor RedM!)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_steam_label.pack(anchor=tk.W)
        self.checkbox_steam_label.bind('<Button-1>', self.toggle_steam_checkbox)
        self.checkbox_steam_label.bind('<Enter>', lambda e: self.checkbox_steam_label.config(fg=COLORS['text_primary']))
        self.checkbox_steam_label.bind('<Leave>', lambda e: self.checkbox_steam_label.config(fg=COLORS['text_secondary']))
        
        self.checkbox_label = tk.Label(
            checkbox_frame,
            text="☐ RedM automatisch starten",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_label.bind('<Button-1>', self.toggle_checkbox)
        self.checkbox_label.bind('<Enter>', lambda e: self.checkbox_label.config(fg=COLORS['text_primary']))
        self.checkbox_label.bind('<Leave>', lambda e: self.checkbox_label.config(fg=COLORS['text_secondary']))
        
        # Auto-Connect - AKTIVIERT (nutzt join_crimsonveil)
        connect_frame = tk.Frame(checkbox_frame, bg=COLORS['bg_panel'])
        connect_frame.pack(anchor=tk.W, pady=(5, 0), fill=tk.X)
        
        self.checkbox_connect_label = tk.Label(
            connect_frame,
            text="☐ Direkt verbinden",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_connect_label.pack(anchor=tk.W)
        self.checkbox_connect_label.bind('<Button-1>', self.toggle_connect_checkbox)
        self.checkbox_connect_label.bind('<Enter>', lambda e: self.checkbox_connect_label.config(fg=COLORS['text_primary']))
        self.checkbox_connect_label.bind('<Leave>', lambda e: self.checkbox_connect_label.config(fg=COLORS['text_secondary'] if not self.auto_connect_var.get() else COLORS['success']))
        
        # Teamspeak Auto-Start Checkbox
        self.checkbox_ts_label = tk.Label(
            checkbox_frame,
            text="☐ TeamSpeak automatisch starten",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_ts_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_ts_label.bind('<Button-1>', self.toggle_ts_checkbox)
        self.checkbox_ts_label.bind('<Enter>', lambda e: self.checkbox_ts_label.config(fg=COLORS['text_primary']))
        self.checkbox_ts_label.bind('<Leave>', lambda e: self.checkbox_ts_label.config(fg=COLORS['text_secondary'] if not self.auto_ts_var.get() else COLORS['success']))
        
        # TeamSpeak Auto-Connect zu CrimsonVeil TS
        ts_connect_frame = tk.Frame(checkbox_frame, bg=COLORS['bg_panel'])
        ts_connect_frame.pack(anchor=tk.W, pady=(5, 0), fill=tk.X)
        
        self.checkbox_ts_connect_label = tk.Label(
            ts_connect_frame,
            text="☐ TS mit CrimsonVeil verbinden",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_ts_connect_label.pack(anchor=tk.W)
        self.checkbox_ts_connect_label.bind('<Button-1>', self.toggle_ts_connect_checkbox)
        self.checkbox_ts_connect_label.bind('<Enter>', lambda e: self.checkbox_ts_connect_label.config(fg=COLORS['text_primary']))
        self.checkbox_ts_connect_label.bind('<Leave>', lambda e: self.checkbox_ts_connect_label.config(fg=COLORS['text_secondary'] if not self.auto_ts_connect_var.get() else COLORS['success']))
        
        # TS Username Eingabe
        ts_user_frame = tk.Frame(ts_connect_frame, bg=COLORS['bg_panel'])
        ts_user_frame.pack(anchor=tk.W, pady=(2, 0))
        
        tk.Label(
            ts_user_frame,
            text="   TS Username: ",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        ).pack(side=tk.LEFT)
        
        # TS Username wird aus Config geladen (Zeile 241)
        # Verwende das Entry aus dem TS Panel oben
        tk.Label(
            ts_user_frame,
            text=f"   Aktuell: {self.ts_username_var.get() or '(nicht gesetzt)'}",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 9, 'italic')
        ).pack(side=tk.LEFT)
        
        # Status Frame
        status_frame = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Steam Status prüfen
        self.steam_path = self.find_steam()
        steam_running = self.is_steam_running()
        steam_status_text = "✓ Gefunden & Gestartet" if steam_running else ("✗ Gefunden aber NICHT gestartet!" if self.steam_path else "✗ Nicht gefunden")
        steam_color = COLORS['success_bright'] if steam_running else COLORS['error']  # ROT wenn nicht gestartet!
        
        tk.Label(
            status_frame,
            text=f"Steam: {steam_status_text}",
            bg=COLORS['bg_panel'],
            fg=steam_color,
            font=('Arial', 9)
        ).pack(anchor=tk.W)
        
        # Game-Client Status
        mode = GAME_MODE
        client_path = None
        client_label = "RedM"
        if mode == 'fivem':
            client_path = self.find_fivem()
            client_label = "FiveM"
        else:
            client_path = self.find_redm()
        client_status = "✓ Gefunden" if client_path else "✗ Nicht gefunden"
        client_color = COLORS['success_bright'] if client_path else COLORS['error']
        
        self.client_status_label = tk.Label(
            status_frame,
            text=f"{client_label}: {client_status}",
            bg=COLORS['bg_panel'],
            fg=client_color,
            font=('Arial', 9)
        )
        self.client_status_label.pack(anchor=tk.W)
        
        # TeamSpeak Status
        self.ts_path = self.find_teamspeak()
        ts_running = self.is_teamspeak_running()
        ts_status_text = "✓ Gefunden & Gestartet" if ts_running else ("✗ Gefunden aber NICHT gestartet!" if self.ts_path else "✗ Nicht gefunden")
        ts_color = COLORS['success_bright'] if ts_running else (COLORS['error'] if self.ts_path else COLORS['text_muted'])
        
        self.ts_status_label = tk.Label(
            status_frame,
            text=f"TeamSpeak: {ts_status_text}",
            bg=COLORS['bg_panel'],
            fg=ts_color,
            font=('Arial', 9)
        )
        self.ts_status_label.pack(anchor=tk.W)
        
    def update_ts_status(self):
        """Aktualisiert die TeamSpeak-Statusanzeige"""
        if not hasattr(self, 'ts_status_label'):
            return
        
        self.ts_path = self.find_teamspeak()
        ts_running = self.is_teamspeak_running()
        ts_status_text = "✓ Gefunden & Gestartet" if ts_running else ("✗ Gefunden aber NICHT gestartet!" if self.ts_path else "✗ Nicht gefunden")
        ts_color = COLORS['success_bright'] if ts_running else (COLORS['error'] if self.ts_path else COLORS['text_muted'])
        
        self.ts_status_label.config(text=f"TeamSpeak: {ts_status_text}", fg=ts_color)
        if hasattr(self, 'ts_path_label') and self.ts_path:
            self.ts_path_label.config(text=str(self.ts_path))
        elif hasattr(self, 'ts_path_label'):
            self.ts_path_label.config(text="Nicht gefunden", fg=COLORS['error'])
        
        # Install Status Labels
        install_frame = tk.Frame(opt_content, bg=COLORS['bg_panel'])
        install_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(
            install_frame,
            text="── INSTALLATION ──",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 8)
        ).pack(anchor=tk.W)
        
        # RedM Auto-Install
        self.checkbox_install_redm_label = tk.Label(
            install_frame,
            text="☐ RedM herunterladen & installieren (falls nicht vorhanden)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_redm_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_redm_label.bind('<Button-1>', self.toggle_install_redm_checkbox)
        self.checkbox_install_redm_label.bind('<Enter>', lambda e: self.checkbox_install_redm_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_redm_label.bind('<Leave>', lambda e: self.checkbox_install_redm_label.config(fg=COLORS['text_secondary'] if not self.auto_install_redm_var.get() else COLORS['success']))
        
        # TS3 Auto-Install
        self.checkbox_install_ts_label = tk.Label(
            install_frame,
            text="☐ TeamSpeak 3 installieren (falls nicht vorhanden)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_ts_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_ts_label.bind('<Button-1>', self.toggle_install_ts_checkbox)
        self.checkbox_install_ts_label.bind('<Enter>', lambda e: self.checkbox_install_ts_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_ts_label.bind('<Leave>', lambda e: self.checkbox_install_ts_label.config(fg=COLORS['text_secondary'] if not self.auto_install_ts_var.get() else COLORS['success']))
        
        # SaltyChat aktivieren
        self.checkbox_install_saltychat_label = tk.Label(
            install_frame,
            text="☐ SaltyChat aktivieren",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_saltychat_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_saltychat_label.bind('<Button-1>', self.toggle_install_saltychat_checkbox)
        self.checkbox_install_saltychat_label.bind('<Enter>', lambda e: self.checkbox_install_saltychat_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_saltychat_label.bind('<Leave>', lambda e: self.checkbox_install_saltychat_label.config(fg=COLORS['text_secondary'] if not self.auto_install_saltychat_var.get() else COLORS['success']))
        
        # YACA aktivieren
        self.checkbox_install_yaca_label = tk.Label(
            install_frame,
            text="☐ YACA aktivieren",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_yaca_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_yaca_label.bind('<Button-1>', self.toggle_install_yaca_checkbox)
        self.checkbox_install_yaca_label.bind('<Enter>', lambda e: self.checkbox_install_yaca_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_yaca_label.bind('<Leave>', lambda e: self.checkbox_install_yaca_label.config(fg=COLORS['text_secondary'] if not getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get() else COLORS['success']))
        
        # FiveM Auto-Install
        self.checkbox_install_fivem_label = tk.Label(
            install_frame,
            text="☐ FiveM herunterladen & installieren (falls nicht vorhanden)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_fivem_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_fivem_label.bind('<Button-1>', self.toggle_install_fivem_checkbox)
        self.checkbox_install_fivem_label.bind('<Enter>', lambda e: self.checkbox_install_fivem_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_fivem_label.bind('<Leave>', lambda e: self.checkbox_install_fivem_label.config(fg=COLORS['text_secondary'] if not self.auto_install_fivem_var.get() else COLORS['success']))
        
        # Mumble Auto-Install
        self.checkbox_install_mumble_label = tk.Label(
            install_frame,
            text="☐ Mumble installieren (für FiveM Voice)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_mumble_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_mumble_label.bind('<Button-1>', self.toggle_install_mumble_checkbox)
        self.checkbox_install_mumble_label.bind('<Enter>', lambda e: self.checkbox_install_mumble_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_mumble_label.bind('<Leave>', lambda e: self.checkbox_install_mumble_label.config(fg=COLORS['text_secondary'] if not self.auto_install_mumble_var.get() else COLORS['success']))
        
                # ═══════════════════════════════════════════════════════════════════════
        # SERVER AUSWAHL & STATUS
        # ═══════════════════════════════════════════════════════════════════════
        server_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        server_panel.pack(fill=tk.X, pady=(0, 15))
        
        server_header = tk.Frame(server_panel, bg=COLORS['accent'], cursor='hand2')
        server_header.pack(fill=tk.X)
        server_header.bind("<Button-1>", lambda e: self.toggle_panel('server'))
        
        self.server_header_label = tk.Label(
            server_header,
            text="▼ SERVER AUSWAHL",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        )
        self.server_header_label.pack(anchor=tk.W, padx=15, pady=8)
        self.server_header_label.bind("<Button-1>", lambda e: self.toggle_panel('server'))
        
        self.server_content = tk.Frame(server_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        self.server_content.pack(fill=tk.X)
        
        # RedM Dropdown
        server_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        server_sel_frame.pack(fill=tk.X, pady=(0, 10))
        self.server_label = tk.Label(server_sel_frame, text="Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'])
        self.server_label.pack(side=tk.LEFT)
        
        self.server_combo = ttk.Combobox(server_sel_frame, values=[self._get_server_display(s) for s in SERVER_CONFIG] if isinstance(SERVER_CONFIG, list) else [], state="readonly", width=30)
        self.server_combo.pack(side=tk.LEFT, padx=10)
        if isinstance(SERVER_CONFIG, list) and SERVER_CONFIG: self.server_combo.set(self._get_server_display(SERVER_CONFIG[0]))
        self.server_combo.bind("<<ComboboxSelected>>", lambda e: (self.update_server_status(), self._apply_voice_plugin_choice()))
        
        add_srv_btn = tk.Button(server_sel_frame, text="➕ / 🔍", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_server)
        add_srv_btn.pack(side=tk.LEFT)
        
        search_srv_btn = tk.Button(server_sel_frame, text="🔎", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.open_server_list)
        search_srv_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        fav_btn = tk.Button(server_sel_frame, text="★", bg=COLORS['bg_panel'], fg=COLORS['gold'], bd=0, cursor='hand2', command=self.toggle_favorite)
        fav_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        test_btn = tk.Button(server_sel_frame, text="🔌 Test", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.test_connection)
        test_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # TS Dropdown
        ts_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        ts_sel_frame.pack(fill=tk.X, pady=(0, 10))
        self.ts_label = tk.Label(ts_sel_frame, text="TS Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'])
        self.ts_label.pack(side=tk.LEFT)
        
        ts_cfg_list = LAUNCHER_CONFIG.get('teamspeak_servers', [])
        if not ts_cfg_list and 'teamspeak' in LAUNCHER_CONFIG:
            ts_cfg_list = [{'name': 'Standard TS', 'host': LAUNCHER_CONFIG['teamspeak']['host'], 'port': LAUNCHER_CONFIG['teamspeak']['port']}]
            LAUNCHER_CONFIG['teamspeak_servers'] = ts_cfg_list
            
        self.ts_combo = ttk.Combobox(ts_sel_frame, values=[s['name'] for s in ts_cfg_list], state="readonly", width=30)
        self.ts_combo.pack(side=tk.LEFT, padx=10)
        if ts_cfg_list: self.ts_combo.set(ts_cfg_list[0]['name'])
            
        add_ts_btn = tk.Button(ts_sel_frame, text="➕", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_ts_server)
        add_ts_btn.pack(side=tk.LEFT)
        
        scan_ts_btn = tk.Button(ts_sel_frame, text="🔎 Scan", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.scan_ts_favorites)
        scan_ts_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Status Label
        self.server_status_label = tk.Label(self.server_content, text="Status: Prüfe...", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 10))
        self.server_status_label.pack(anchor=tk.W, pady=2)
        self.server_players_label = tk.Label(self.server_content, text="Spieler: -", bg=COLORS['bg_panel'], fg=COLORS['text_muted'], font=('Arial', 9))
        self.server_players_label.pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════════════
        # LOG PANEL
        # ═══════════════════════════════════════════════════════════════════════
        log_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        log_panel.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Panel header
        log_header = tk.Frame(log_panel, bg=COLORS['accent'])
        log_header.pack(fill=tk.X)
        
        tk.Label(
            log_header,
            text="📝 LOG",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=8)
        
        # Log Action Buttons
        log_btn_frame = tk.Frame(log_header, bg=COLORS['accent'])
        log_btn_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Button(
            log_btn_frame,
            text="KOPIEREN",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            bd=0,
            cursor='hand2',
            font=('Arial', 8, 'bold'),
            command=self.copy_log
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        tk.Button(
            log_btn_frame,
            text="LEEREN",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            bd=0,
            cursor='hand2',
            font=('Arial', 8, 'bold'),
            command=self.clear_log
        ).pack(side=tk.LEFT)
        
        # Log content
        log_content = tk.Frame(log_panel, bg=COLORS['bg_dark'])
        log_content.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        scrollbar = tk.Scrollbar(log_content, bg=COLORS['bg_dark'], troughcolor=COLORS['bg_panel'])
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(
            log_content,
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            yscrollcommand=scrollbar.set,
            state=tk.DISABLED,
            wrap=tk.WORD,
            font=('Consolas', 9),
            padx=10,
            pady=10,
            bd=0,
            highlightthickness=0
        )
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # ═══════════════════════════════════════════════════════════════════════
        # ACTION BUTTONS (nur Refresh + Exit)
        # ═══════════════════════════════════════════════════════════════════════
        buttons_frame = tk.Frame(content, bg=COLORS['bg_dark'])
        buttons_frame.pack(fill=tk.X)
        
        # Bottom buttons row
        bottom_frame = tk.Frame(buttons_frame, bg=COLORS['bg_dark'])
        bottom_frame.pack(fill=tk.X)
        
        # Refresh Button
        self.refresh_canvas = tk.Canvas(
            bottom_frame,
            bg=COLORS['bg_panel'],
            highlightthickness=0,
            height=35,
            width=265
        )
        self.refresh_canvas.pack(side=tk.LEFT)
        
        self.refresh_canvas.create_text(
            132, 17,
            text="🔄 AKTUALISIEREN",
            fill=COLORS['text_secondary'],
            font=('Arial', 10, 'bold'),
            anchor='center'
        )
        
        self.refresh_canvas.bind('<Enter>', lambda e: self.refresh_canvas.config(bg=COLORS['bg_hover']))
        self.refresh_canvas.bind('<Leave>', lambda e: self.refresh_canvas.config(bg=COLORS['bg_panel']))
        self.refresh_canvas.bind('<Button-1>', lambda e: self.scan_cache())
        self.refresh_canvas.bind('<Motion>', lambda e: self.refresh_canvas.config(cursor='hand2'))
        
        # Exit Button
        self.exit_canvas = tk.Canvas(
            bottom_frame,
            bg=COLORS['bg_panel'],
            highlightthickness=0,
            height=35,
            width=265
        )
        self.exit_canvas.pack(side=tk.RIGHT)
        
        self.exit_canvas.create_text(
            132, 17,
            text="BEENDEN",
            fill=COLORS['text_secondary'],
            font=('Arial', 10, 'bold'),
            anchor='center'
        )
        
        self.exit_canvas.bind('<Enter>', lambda e: self.exit_canvas.config(bg=COLORS['bg_hover']))
        self.exit_canvas.bind('<Leave>', lambda e: self.exit_canvas.config(bg=COLORS['bg_panel']))
        self.exit_canvas.bind('<Button-1>', lambda e: self.root.quit())
        self.exit_canvas.bind('<Motion>', lambda e: self.exit_canvas.config(cursor='hand2'))
        
        # Initial log
        self.log("ZauberPoets Launcher gestartet")
        self.log(f"Cache-Pfad: {CACHE_PATH}")
        
        # Auto-Scan beim Start
        self.root.after(500, self.auto_init)
    
    def auto_init(self):
        """Automatische Initialisierung beim Start"""
        self.log("Auto-Scan wird gestartet...")
        
        # Steam prüfen
        self.steam_path = self.find_steam()
        steam_running = self.is_steam_running()
        if steam_running:
            self.log("✓ Steam läuft bereits")
        elif self.steam_path:
            self.log(f"✓ Steam gefunden: {self.steam_path}")
        else:
            self.log("✗ Steam nicht gefunden - bitte manuell starten vor RedM!")
        
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        
        # Game-Client suchen
        if mode == 'fivem':
            if not getattr(self, 'fivem_path', None):
                self.fivem_path = self.find_fivem()
            if self.fivem_path:
                self.log(f"✓ FiveM gefunden: {self.fivem_path}")
            else:
                self.log("✗ FiveM nicht gefunden - manuell wählen oder installieren")
        else:
            if not self.redm_path:
                self.redm_path = self.find_redm()
                if self.redm_path:
                    self.log(f"✓ RedM gefunden: {self.redm_path}")
                else:
                    self.log("✗ RedM nicht gefunden - manuell wählen oder installieren")
        
        # Cache scannen
        self.scan_cache()
        
        # Server Status prüfen
        self.update_server_status()
        
        # Voice Plugins erkennen (YACA / SaltyChat / FiveM)
        self.detect_voice_plugins_on_start()
        
        # Voice Plugin Mapping laden
        if hasattr(self, 'voice_map_listbox'):
            self.refresh_voice_plugin_map()
        
        # Initial voice plugin UI auf Spiel-Modus anpassen
        self._rebuild_voice_plugin_ui()
        self._apply_voice_plugin_choice()
        
        # Labels an Spiel-Modus anpassen
        if hasattr(self, 'server_label'):
            self.server_label.config(text="FiveM Server:" if mode == 'fivem' else "Server:")
        if hasattr(self, 'ts_label') and hasattr(self, 'ts_combo'):
            if mode == 'fivem':
                self.ts_label.pack_forget()
                self.ts_combo.pack_forget()
        
        # Tips anzeigen
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        if mode == 'redm':
            if self.redm_path and not self.auto_start_var.get():
                self.log("Tip: Aktiviere 'RedM automatisch starten' für Komfort")
            if self.steam_path and not steam_running and not self.auto_steam_var.get():
                self.log("Tip: Aktiviere 'Steam automatisch starten' damit RedM keine Probleme macht")
        else:
            if self.fivem_path and not self.auto_start_var.get():
                self.log(f"Tip: Aktiviere '{game_label} automatisch starten' für Komfort")
        
        # Pfade in UI aktualisieren
        self.rescan_paths()
        
        # TeamSpeak-Statusanzeige aktualisieren
        self.update_ts_status()
    
    def detect_voice_plugins_on_start(self):
        """Erkennt Voice-Plugins vor dem Start"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        if mode == 'fivem':
            fivem_plugin_paths = [
                Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "FiveM Application Data" / "plugins",
                Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "plugins",
            ]
            salty_found = False
            mumble_found = False
            for plugin_path in fivem_plugin_paths:
                if plugin_path.exists():
                    if list(plugin_path.glob('*saltychat*')): salty_found = True
                    if list(plugin_path.glob('*mumble*')): mumble_found = True
            if salty_found:
                self.log("ℹ️ SaltyChat (FiveM) erkannt")
            if mumble_found:
                self.log("ℹ️ Mumble (FiveM) erkannt")
        else:
            plugins = self.check_ts_voice_plugins()
            if plugins.get('yaca') and not plugins.get('saltychat'):
                self.log("ℹ️ YACA erkannt (ohne SaltyChat)")
            elif plugins.get('saltychat') and not plugins.get('yaca'):
                self.log("ℹ️ SaltyChat erkannt")
            elif plugins.get('yaca') and plugins.get('saltychat'):
                self.log("ℹ️ Beide Plugins erkannt")
    
    def update_server_status(self):
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_label: return
        server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0])
        
        if hasattr(self, '_status_timer'):
            self.root.after_cancel(self._status_timer)
            
        def check():
            import urllib.request, json
            ports = [server.get('info_port'), server.get('port'), 30120, 40120]
            ports = [p for p in ports if p]
            online = False
            players = 0
            max_players = server.get('max_players', 64)
            
            for port in set(ports):
                try:
                    # Nutze User-Agent (wichtig für CrimsonVeil und andere CFX Server)
                    url_dyn = f"http://{server['host']}:{port}/dynamic.json"
                    req = urllib.request.Request(url_dyn, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=3) as r:
                        data = json.loads(r.read().decode())
                        players = data.get('clients', players)
                        max_players = data.get('sv_maxclients', max_players)
                        online = True
                        break
                except: pass
                
                if not online:
                    try:
                        url_info = f"http://{server['host']}:{port}/info.json"
                        req = urllib.request.Request(url_info, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(req, timeout=3) as r:
                            data = json.loads(r.read().decode())
                            players = data.get('clients', players)
                            max_players = data.get('sv_maxclients', max_players)
                            online = True
                            break
                    except: pass
                    
            if online:
                self.root.after(0, lambda: self.server_status_label.config(text="Status: 🟢 ONLINE", fg=COLORS['success_bright']))
                self.root.after(0, lambda: self.server_players_label.config(text=f"Spieler: {players} / {max_players}"))
            else:
                self.root.after(0, lambda: self.server_status_label.config(text="Status: 🔴 OFFLINE", fg=COLORS['error']))
                self.root.after(0, lambda: self.server_players_label.config(text="Spieler: -", fg=COLORS['text_muted']))
                
        import threading
        threading.Thread(target=check, daemon=True).start()
        self._status_timer = self.root.after(15000, self.update_server_status)

    def _update_server_ui(self, status_text, status_color, players_text):
        """Aktualisiert die Server Status Labels im UI"""
        self.server_status_label.config(text=f"Status: {status_text}", fg=status_color)
        self.server_players_label.config(text=players_text)
    
    def test_connection(self):
        """Testet die Verbindung zum aktuell gewählten Server"""
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
        if not server:
            messagebox.showinfo("Verbindungstest", "Kein Server ausgewählt.")
            return
        
        self.log("═══ VERBINDUNGSTEST ═══")
        self.log(f"Teste {server['name']} ({server['host']}:{server.get('port', 30120)})...")
        
        def check():
            import urllib.request, json
            ports = [server.get('info_port'), server.get('port'), 30120, 40120]
            ports = [p for p in ports if p]
            online = False
            players = 0
            max_players = server.get('max_players', 64)
            used_port = None
            
            for port in set(ports):
                try:
                    url_dyn = f"http://{server['host']}:{port}/dynamic.json"
                    req = urllib.request.Request(url_dyn, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=5) as r:
                        data = json.loads(r.read().decode())
                        players = data.get('clients', players)
                        max_players = data.get('sv_maxclients', max_players)
                        online = True
                        used_port = port
                        break
                except:
                    pass
            
            if not online:
                for port in set(ports):
                    try:
                        url_info = f"http://{server['host']}:{port}/info.json"
                        req = urllib.request.Request(url_info, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(req, timeout=5) as r:
                            data = json.loads(r.read().decode())
                            players = data.get('clients', players)
                            max_players = data.get('sv_maxclients', max_players)
                            online = True
                            used_port = port
                            break
                    except:
                        pass
            
            if online:
                self.root.after(0, lambda: messagebox.showinfo(
                    "Verbindungstest",
                    f"Server erreichbar!\n\n"
                    f"Server: {server['name']}\n"
                    f"Host: {server['host']}:{used_port}\n"
                    f"Spieler: {players} / {max_players}\n"
                    f"Status: 🟢 ONLINE"
                ))
                self.root.after(0, lambda: self.log(f"✓ Test erfolgreich: {server['name']} ist online ({players}/{max_players})"))
            else:
                self.root.after(0, lambda: messagebox.showwarning(
                    "Verbindungstest",
                    f"Server nicht erreichich!\n\n"
                    f"Server: {server['name']}\n"
                    f"Host: {server['host']}\n"
                    f"Status: 🔴 OFFLINE"
                ))
                self.root.after(0, lambda: self.log(f"✗ Test fehlgeschlagen: {server['name']} ist offline"))
        
        import threading
        threading.Thread(target=check, daemon=True).start()
    
    def toggle_favorite(self):
        """Macht den aktuell gewählten Server zum Favoriten"""
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_label:
            return
        
        server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), None)
        if not server:
            return
        
        if server.get('favorite'):
            server['favorite'] = False
            self.log(f"★ {server['name']} aus Favoriten entfernt")
        else:
            server['favorite'] = True
            self.log(f"★ {server['name']} zu Favoriten hinzugefügt")
        
        self._refresh_server_combo()
        save_config({'servers': SERVER_CONFIG, **LAUNCHER_CONFIG})
    
    def _refresh_server_combo(self):
        """Aktualisiert die Server-ComboBox"""
        if not hasattr(self, 'server_combo'):
            return
        
        current = self.server_combo.get()
        values = []
        favorite = [s for s in SERVER_CONFIG if s.get('favorite')]
        others = [s for s in SERVER_CONFIG if not s.get('favorite')]
        
        for s in favorite + others:
            values.append(self._get_server_display(s))
        
        self.server_combo['values'] = values
        if current in values:
            self.server_combo.set(current)
        elif values:
            self.server_combo.set(values[0])
    
    def scan_ts_favorites(self):
        """Scannt TeamSpeak-Favoriten und Verbindungen und fügt sie zur Serverliste hinzu"""
        import sqlite3
        from pathlib import Path
        
        ts_paths = [
            Path(os.environ.get('APPDATA', '')) / 'TS3Client' / 'settings.db',
            Path(os.environ.get('APPDATA', '')) / 'TS3Client' / 'settings_8.db',
        ]
        
        ts_servers = []
        for db_path in ts_paths:
            if not db_path.exists():
                continue
            try:
                conn = sqlite3.connect(str(db_path))
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [row[0] for row in cursor.fetchall()]
                
                # LastUsedServer aus Connecting-Tabelle
                if 'Connecting' in tables:
                    cursor.execute("SELECT value FROM Connecting WHERE key = 'LastUsedServer'")
                    row = cursor.fetchone()
                    if row and row[0]:
                        ts_servers.append({'host': row[0], 'name': 'Letzter TS-Server'})
                
                # Versuche Bookmarks aus ProtobufItems zu lesen
                if 'ProtobufItems' in tables:
                    cursor.execute("SELECT value FROM ProtobufItems WHERE key != 'Checksum'")
                    for (blob,) in cursor.fetchall():
                        try:
                            parsed = self._parse_ts_protobuf(blob)
                            ts_servers.extend(parsed)
                        except:
                            pass
                
                conn.close()
            except:
                pass
        
        # Versuche ClientQuery wenn TS läuft
        if self.is_teamspeak_running():
            try:
                clientquery_servers = self._get_ts_servers_via_clientquery()
                ts_servers.extend(clientquery_servers)
            except:
                pass
        
        if not ts_servers:
            self.log("Keine TS-Favoriten/Verbindungen gefunden")
            messagebox.showinfo("TS Scan", "Keine TeamSpeak-Favoriten oder Verbindungen gefunden.")
            return
        
        added = 0
        for ts_server in ts_servers:
            host = ts_server.get('host')
            if not host:
                continue
            
            # Duplikate vermeiden
            existing = [s for s in SERVER_CONFIG if s.get('host') == host]
            if existing:
                continue
            
            name = ts_server.get('name') or f"TS Server {host}"
            SERVER_CONFIG.append({
                'name': name,
                'host': host,
                'port': 9987,
                'info_port': 10011,
                'max_players': 64,
                'favorite': False
            })
            added += 1
        
        if added > 0:
            save_config({'servers': SERVER_CONFIG, **LAUNCHER_CONFIG})
            self._refresh_server_combo()
            self.log(f"✓ {added} TS-Server zur Liste hinzugefügt")
            messagebox.showinfo("TS Scan", f"{added} TeamSpeak-Server zur Liste hinzugefügt!")
        else:
            self.log("TS-Server bereits vorhanden")
            messagebox.showinfo("TS Scan", "Alle gefundenen TS-Server sind bereits vorhanden.")
    
    def _parse_ts_protobuf(self, blob):
        """Parst TeamSpeak Protobuf-Daten für Server-Infos"""
        servers = []
        try:
            from google.protobuf import descriptor_pb2
            items = descriptor_pb2.FileDescriptorSet()
            items.ParseFromString(blob)
            for proto in items.file:
                for msg in proto.message_type:
                    if msg.name == 'ServerData':
                        for field in msg.field:
                            if field.name == 'connectEndPoints':
                                # Versuche die Verbindungsdaten zu extrahieren
                                try:
                                    # Einfache Extraktion von IP:Port aus den Rohdaten
                                    data_str = str(blob)
                                    import re
                                    ip_matches = re.findall(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(?::\d+)?\b', data_str)
                                    for ip_match in ip_matches:
                                        if ':' in ip_match:
                                            host, port = ip_match.rsplit(':', 1)
                                        else:
                                            host = ip_match
                                            port = '9987'
                                        servers.append({
                                            'host': host,
                                            'port': int(port),
                                            'name': f'TS Server {host}'
                                        })
                                except:
                                    pass
        except:
            pass
        return servers
    
    def _get_ts_servers_via_clientquery(self):
        """Versucht TS-Server über ClientQuery zu holen"""
        servers = []
        try:
            import socket
            import time
            
            # ClientQuery läuft standardmäßig auf Port 25639
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            sock.connect(('127.0.0.1', 25639))
            
            # Sende Befehle
            sock.send(b'use 1\n')
            time.sleep(0.2)
            sock.send(b'serverlist\n')
            time.sleep(0.5)
            
            # Lese Antwort
            response = sock.recv(4096).decode('utf-8', errors='ignore')
            sock.close()
            
            # Parse serverlist Antwort
            import re
            # Typisches Format: server_id=1 server_name=...
            for line in response.split('\n'):
                if 'server_ip=' in line or 'server_port=' in line:
                    try:
                        ip_match = re.search(r'server_ip=([^\s]+)', line)
                        port_match = re.search(r'server_port=(\d+)', line)
                        name_match = re.search(r'server_name=([^\s]+)', line)
                        
                        if ip_match:
                            host = ip_match.group(1)
                            port = int(port_match.group(1)) if port_match else 9987
                            name = name_match.group(1) if name_match else f'TS Server {host}'
                            servers.append({
                                'host': host,
                                'port': port,
                                'name': name
                            })
                    except:
                        pass
        except:
            pass
        
        return servers
    
    def toggle_options_panel(self):
        """Klappt die OPTIONEN-Panels auf/zu"""
        if not hasattr(self, '_options_visible'):
            self._options_visible = True
        
        self._options_visible = not self._options_visible
        
        if hasattr(self, 'options_content'):
            if self._options_visible:
                self.options_content.pack(fill=tk.X, padx=15, pady=(0, 10))
            else:
                self.options_content.pack_forget()
        
        if hasattr(self, 'toggle_opt_btn'):
            self.toggle_opt_btn.config(text="▲" if not self._options_visible else "▼")
        
        self.log(f"OPTIONEN {'eingeklappt' if not self._options_visible else 'ausgeklappt'}")

    
    def on_clear_hover(self, event):
        pass
    
    def on_clear_leave(self, event):
        pass
    
    def toggle_steam_checkbox(self, event):
        current = self.auto_steam_var.get()
        self.auto_steam_var.set(not current)
        if self.auto_steam_var.get():
            self.checkbox_steam_label.config(text="☑ Steam automatisch starten (vor RedM!)", fg=COLORS['crimson_bright'])
            self.log("Steam Auto-Start aktiviert")
        else:
            self.checkbox_steam_label.config(text="☐ Steam automatisch starten (vor RedM!)", fg=COLORS['text_secondary'])
            self.log("Steam Auto-Start deaktiviert")
    
    def toggle_checkbox(self, event):
        current = self.auto_start_var.get()
        self.auto_start_var.set(not current)
        if self.auto_start_var.get():
            self.checkbox_label.config(text="☑ RedM automatisch starten", fg=COLORS['crimson_bright'])
            self.log("RedM Auto-Start aktiviert")
        else:
            self.checkbox_label.config(text="☐ RedM automatisch starten", fg=COLORS['text_secondary'])
            self.log("RedM Auto-Start deaktiviert")
    
    def toggle_connect_checkbox(self, event):
        current = self.auto_connect_var.get()
        self.auto_connect_var.set(not current)
        if self.auto_connect_var.get():
            self.checkbox_connect_label.config(text="☑ Direkt verbinden", fg=COLORS['crimson_bright'])
            selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
            selected_server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
            server_name = selected_server['name'] if selected_server else 'Server'
            self.log(f"Auto-Connect aktiviert ({server_name})")
            # Auto-Start auch aktivieren wenn Connect aktiv
            if not self.auto_start_var.get():
                self.auto_start_var.set(True)
                self.checkbox_label.config(text="☑ RedM automatisch starten", fg=COLORS['crimson_bright'])
        else:
            self.checkbox_connect_label.config(text="☐ Direkt verbinden", fg=COLORS['text_secondary'])
            self.log("Auto-Connect deaktiviert")
    
    def toggle_ts_checkbox(self, event):
        current = self.auto_ts_var.get()
        self.auto_ts_var.set(not current)
        if self.auto_ts_var.get():
            self.checkbox_ts_label.config(text="☑ TeamSpeak automatisch starten", fg=COLORS['crimson_bright'])
            self.log("TeamSpeak Auto-Start aktiviert")
        else:
            self.checkbox_ts_label.config(text="☐ TeamSpeak automatisch starten", fg=COLORS['text_secondary'])
            self.log("TeamSpeak Auto-Start deaktiviert")
    
    def toggle_ts_connect_checkbox(self, event):
        current = self.auto_ts_connect_var.get()
        self.auto_ts_connect_var.set(not current)
        if self.auto_ts_connect_var.get():
            self.checkbox_ts_connect_label.config(text="☑ TS mit CrimsonVeil verbinden", fg=COLORS['crimson_bright'])
            self.log("TS Auto-Connect zu CrimsonVeil aktiviert")
            # TS Start auch aktivieren wenn Connect aktiv
            if not self.auto_ts_var.get():
                self.auto_ts_var.set(True)
                self.checkbox_ts_label.config(text="☑ TeamSpeak automatisch starten", fg=COLORS['crimson_bright'])
        else:
            self.checkbox_ts_connect_label.config(text="☐ TS mit CrimsonVeil verbinden", fg=COLORS['text_secondary'])
            self.log("TS Auto-Connect deaktiviert")
    
    def toggle_install_redm_checkbox(self, event):
        current = self.auto_install_redm_var.get()
        self.auto_install_redm_var.set(not current)
        if self.auto_install_redm_var.get():
            self.checkbox_install_redm_label.config(text="☑ RedM herunterladen & installieren", fg=COLORS['crimson_bright'])
            self.log("RedM Auto-Install aktiviert")
        else:
            self.checkbox_install_redm_label.config(text="☐ RedM herunterladen & installieren", fg=COLORS['text_secondary'])
            self.log("RedM Auto-Install deaktiviert")
    
    def toggle_install_ts_checkbox(self, event):
        current = self.auto_install_ts_var.get()
        self.auto_install_ts_var.set(not current)
        if self.auto_install_ts_var.get():
            self.checkbox_install_ts_label.config(text="☑ TeamSpeak 3 installieren", fg=COLORS['crimson_bright'])
            self.log("TS3 Auto-Install aktiviert")
        else:
            self.checkbox_install_ts_label.config(text="☐ TeamSpeak 3 installieren", fg=COLORS['text_secondary'])
            self.log("TS3 Auto-Install deaktiviert")
    
    def toggle_install_saltychat_checkbox(self, event):
        current = self.auto_install_saltychat_var.get()
        self.auto_install_saltychat_var.set(not current)
        if self.auto_install_saltychat_var.get():
            self.checkbox_install_saltychat_label.config(text="☑ SaltyChat Plugin installieren", fg=COLORS['crimson_bright'])
            self.log("SaltyChat Auto-Install aktiviert")
        else:
            self.checkbox_install_saltychat_label.config(text="☐ SaltyChat Plugin installieren", fg=COLORS['text_secondary'])
            self.log("SaltyChat Auto-Install deaktiviert")
    
    def toggle_install_yaca_checkbox(self, event):
        current = getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get()
        self.auto_install_yaca_var.set(not current)
        if self.auto_install_yaca_var.get():
            self.checkbox_install_yaca_label.config(text="☑ YACA Plugin installieren", fg=COLORS['crimson_bright'])
            self.log("YACA Auto-Install aktiviert")
        else:
            self.checkbox_install_yaca_label.config(text="☐ YACA Plugin installieren", fg=COLORS['text_secondary'])
            self.log("YACA Auto-Install deaktiviert")
    
    def toggle_install_fivem_checkbox(self, event):
        current = self.auto_install_fivem_var.get()
        self.auto_install_fivem_var.set(not current)
        if self.auto_install_fivem_var.get():
            self.checkbox_install_fivem_label.config(text="☑ FiveM herunterladen & installieren (falls nicht vorhanden)", fg=COLORS['crimson_bright'])
            self.log("FiveM Auto-Install aktiviert")
        else:
            self.checkbox_install_fivem_label.config(text="☐ FiveM herunterladen & installieren (falls nicht vorhanden)", fg=COLORS['text_secondary'])
            self.log("FiveM Auto-Install deaktiviert")
    
    def toggle_install_mumble_checkbox(self, event):
        current = self.auto_install_mumble_var.get()
        self.auto_install_mumble_var.set(not current)
        if self.auto_install_mumble_var.get():
            self.checkbox_install_mumble_label.config(text="☑ Mumble installieren (für FiveM Voice)", fg=COLORS['crimson_bright'])
            self.log("Mumble Auto-Install aktiviert")
        else:
            self.checkbox_install_mumble_label.config(text="☐ Mumble installieren (für FiveM Voice)", fg=COLORS['text_secondary'])
            self.log("Mumble Auto-Install deaktiviert")
    
    def toggle_autostart_checkbox(self, event):
        """Toggle für Windows Autostart"""
        current = self.autostart_enabled_var.get()
        self.autostart_enabled_var.set(not current)
        if self.autostart_enabled_var.get():
            self.checkbox_autostart_label.config(text="☑ Mit Windows starten", fg=COLORS['crimson_bright'])
            self.log("Windows Autostart aktiviert")
            AutostartManager.add_to_autostart()
        else:
            self.checkbox_autostart_label.config(text="☐ Mit Windows starten", fg=COLORS['text_secondary'])
            self.log("Windows Autostart deaktiviert")
            AutostartManager.remove_from_autostart()
    
    def toggle_limit_checkbox(self, event):
        """Toggle für Leben am Limit"""
        current = self.leben_am_limit_var.get()
        self.leben_am_limit_var.set(not current)
        if self.leben_am_limit_var.get():
            self.checkbox_limit_label.config(text="☑ Leben am Limit", fg=COLORS['crimson_bright'])
            self.log("Leben am Limit aktiviert - Sicherheitsabfragen deaktiviert")
        else:
            self.checkbox_limit_label.config(text="☐ Leben am Limit", fg=COLORS['text_secondary'])
            self.log("Leben am Limit deaktiviert - Sicherheitsabfragen aktiviert")
    
    def toggle_minimize_checkbox(self, event):
        """Toggle für Launcher nach Start minimieren"""
        current = self.auto_minimize_var.get()
        self.auto_minimize_var.set(not current)
        if self.auto_minimize_var.get():
            self.checkbox_minimize_label.config(text="☑ Launcher nach Start minimieren", fg=COLORS['crimson_bright'])
            self.log("Auto-Minimize aktiviert")
        else:
            self.checkbox_minimize_label.config(text="☐ Launcher nach Start minimieren", fg=COLORS['text_secondary'])
            self.log("Auto-Minimize deaktiviert")
    
    def change_language(self, event=None):
        global LANG
        LANG = self.lang_var.get()
        try:
            config = load_config()
            config['language'] = LANG
            save_config(config)
            LAUNCHER_CONFIG['language'] = LANG
        except:
            pass
        self.log(f"Sprache geändert: {LANG}")
        messagebox.showinfo("Sprache", f"Sprache auf '{LANG}' geändert.\nStarte den Launcher neu, um alle Texte zu aktualisieren.", parent=self.root)
    
    def log(self, message):
        """Fügt eine Nachricht zum Log hinzu UND schreibt in Datei"""
        from datetime import datetime
        import os
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {message}\n"
        
        # GUI Log
        try:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.insert(tk.END, log_line)
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
        except:
            pass  # log_text existiert noch nicht
        
        # Datei Log - mehrere Versuche
        try:
            # Versuche im Tool-Ordner
            log_dir = Path(os.environ.get('TEMP', '.'))
            log_file = log_dir / "crimson_cache_clearer.log"
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_line)
        except:
            try:
                # Fallback: Im aktuellen Verzeichnis
                with open("crimson_cache_clearer.log", 'a', encoding='utf-8') as f:
                    f.write(log_line)
            except:
                pass
    
    def find_steam(self):
        """Findet den Steam-Client zuverlässig"""
        import os
        from pathlib import Path
        
        steam_paths = [
            Path(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)')) / "Steam" / "steam.exe",
            Path(os.environ.get('ProgramFiles', 'C:\\Program Files')) / "Steam" / "steam.exe",
            Path("C:/") / "Program Files (x86)" / "Steam" / "steam.exe",
            Path("C:/") / "Program Files" / "Steam" / "steam.exe",
            Path(os.environ.get('STEAMPATH', '')) / "steam.exe",
        ]
        
        # Auch Registry prüfen
        try:
            import winreg
            reg_paths = [
                (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Valve\Steam", "InstallPath"),
            ]
            for hkey, path, value in reg_paths:
                try:
                    with winreg.OpenKey(hkey, path) as key:
                        steam_path = winreg.QueryValueEx(key, value)[0]
                        if steam_path:
                            steam_exe = Path(steam_path.replace('/', '\\')) / "steam.exe"
                            if steam_exe.exists():
                                return steam_exe
                except:
                    pass
        except:
            pass
        
        for path in steam_paths:
            if path and path.exists():
                return path
        
        return None
    
    def is_steam_running(self):
        """Prüft zuverlässig ob Steam läuft (Process + Mutex)"""
        import subprocess
        import os
        
        try:
            # Methode 1: tasklist prüfen
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq steam.exe'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if 'steam.exe' in result.stdout.lower():
                return True
        except:
            pass
        
        try:
            # Methode 2: WMIC prüfen
            result = subprocess.run(
                ['wmic', 'process', 'where', 'name="steam.exe"', 'get', 'ProcessId'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and 'ProcessId' in result.stdout:
                lines = [l.strip() for l in result.stdout.strip().split('\n') if l.strip().isdigit()]
                if len(lines) > 0:
                    return True
        except:
            pass
        
        try:
            # Methode 3: PowerShell Get-Process
            result = subprocess.run(
                ['powershell', '-Command', 'Get-Process steam -ErrorAction SilentlyContinue | Select-Object -First 1'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if 'steam' in result.stdout.lower() and 'Id' in result.stdout:
                return True
        except:
            pass
        
        return False
    
    def start_steam(self):
        """Startet Steam zuverlässig"""
        import subprocess
        import time
        
        if self.steam_path and self.steam_path.exists():
            try:
                self.log(f"Starte Steam: {self.steam_path}")
                subprocess.Popen(
                    [str(self.steam_path)],
                    shell=False,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
                self.log("✓ Steam gestartet!")
                self.log("  Warte 10 Sekunden auf Steam-Start...")
                time.sleep(10)
                return True
            except Exception as e:
                self.log(f"✗ Steam-Start fehlgeschlagen: {str(e)}")
                return False
        else:
            self.log("✗ Steam nicht gefunden!")
            return False
    
    def find_teamspeak(self):
        """Findet TeamSpeak 3 oder 5 Client"""
        from pathlib import Path
        import os
        import winreg
        
        # TeamSpeak 5 (neuer)
        ts5_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "TeamSpeak" / "TeamSpeak.exe",
            Path(os.environ.get('PROGRAMFILES', '')) / "TeamSpeak" / "TeamSpeak.exe",
            Path(os.environ.get('PROGRAMFILES(X86)', '')) / "TeamSpeak" / "TeamSpeak.exe",
        ]
        
        # TeamSpeak 3 (klassisch) - Standardpfade
        ts3_paths = [
            Path(os.environ.get('PROGRAMFILES', '')) / "TeamSpeak 3 Client" / "ts3client_win64.exe",
            Path(os.environ.get('PROGRAMFILES(X86)', '')) / "TeamSpeak 3 Client" / "ts3client_win64.exe",
            Path(os.environ.get('PROGRAMFILES', '')) / "TeamSpeak 3 Client" / "ts3client_win32.exe",
            Path(os.environ.get('PROGRAMFILES(X86)', '')) / "TeamSpeak 3 Client" / "ts3client_win32.exe",
        ]
        
        # Prüfe TS5 zuerst
        for path in ts5_paths:
            if path.exists():
                return path
        
        # Registry suchen (TS3) - Registry gibt ORDNER zurück, nicht exe!
        try:
            reg_paths = [
                (winreg.HKEY_CURRENT_USER, r"Software\TeamSpeak 3 Client"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\TeamSpeak 3 Client"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\TeamSpeak 3 Client"),
            ]
            for hkey, path in reg_paths:
                try:
                    with winreg.OpenKey(hkey, path) as key:
                        ts_folder = winreg.QueryValue(key, None)
                        if ts_folder:
                            # Registry gibt Ordner zurück, wir brauchen die exe!
                            ts_exe = Path(ts_folder) / "ts3client_win64.exe"
                            if ts_exe.exists():
                                return ts_exe
                            # Fallback auf 32-bit
                            ts_exe = Path(ts_folder) / "ts3client_win32.exe"
                            if ts_exe.exists():
                                return ts_exe
                except:
                    pass
        except:
            pass
        
        # Prüfe TS3 Standardpfade (falls Registry nichts gefunden hat)
        for path in ts3_paths:
            if path.exists():
                return path
        
        return None
    
    def is_teamspeak_running(self):
        """Prüft ob TeamSpeak läuft"""
        import subprocess
        
        # Methode 1: tasklist mit allen bekannten TS-Namen
        ts_names = ['TeamSpeak.exe', 'ts3client_win64.exe', 'ts3client_win32.exe', 'ts3client.exe', 'TeamSpeak']
        for name in ts_names:
            try:
                result = subprocess.run(
                    ['tasklist', '/FI', f'IMAGENAME eq {name}', '/NH'],
                    capture_output=True, text=True, timeout=3
                )
                if name in result.stdout:
                    return True
            except:
                pass
        
        # Methode 2: PowerShell als universeller Fallback
        try:
            result = subprocess.run(
                ['powershell', '-Command', 'Get-Process | Where-Object {$_.ProcessName -like "*teamspeak*" -or $_.ProcessName -like "*ts3*"} | Select-Object -First 1 -ExpandProperty ProcessName'],
                capture_output=True, text=True, timeout=3
            )
            output = result.stdout.strip()
            if output and any(x in output.lower() for x in ['teamspeak', 'ts3']):
                return True
        except:
            pass
        
        return False
    
    def check_ts_voice_plugins(self):
        """Prüft ob YACA oder SaltyChat in TS3/TS5 installiert ist"""
        from pathlib import Path
        import os
        
        ts3_plugin_paths = [
            Path(os.environ.get('APPDATA', '')) / 'TS3Client' / 'plugins',
            Path(os.environ.get('LOCALAPPDATA', '')) / 'TeamSpeak 3 Client' / 'plugins',
        ]
        ts5_plugin_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / 'TeamSpeak' / 'Default' / 'plugins',
        ]
        all_plugin_paths = ts3_plugin_paths + ts5_plugin_paths
        
        yaca_found = False
        saltychat_found = False
        
        for plugin_path in all_plugin_paths:
            if plugin_path.exists():
                yaca_files = list(plugin_path.glob('yaca*'))
                if yaca_files:
                    yaca_found = True
                salty_files = list(plugin_path.glob('saltychat*'))
                if salty_files:
                    saltychat_found = True
        
        return {'yaca': yaca_found, 'saltychat': saltychat_found}
    
    def show_voice_plugin_warning(self):
        """Zeigt Warnung wenn YACA statt SaltyChat verwendet wird"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        if mode == 'fivem':
            return
        plugins = self.check_ts_voice_plugins()
        
        if plugins.get('yaca') and not plugins.get('saltychat'):
            self.log("⚠️ YACA erkannt! Bitte SaltyChat verwenden.")
            self.log("   In TS: Tools → Options → Addons → YACA deaktivieren, SaltyChat aktivieren, dann TS neu starten.")
            
            try:
                from tkinter import messagebox
                messagebox.showwarning(
                    "Voice Plugin Hinweis",
                    "YACA (Voice Plugin) erkannt!\n\n"
                    "Bitte wechsle in TeamSpeak:\n"
                    "Tools → Options → Addons\n"
                    "• YACA deaktivieren\n"
                    "• SaltyChat aktivieren\n\n"
                    "Danach TeamSpeak neu starten."
                )
            except:
                pass
            
            return True
        
        return False
    
    def start_teamspeak(self):
        """Startet TeamSpeak - nur wenn nicht bereits läuft"""
        import subprocess
        from tkinter import messagebox
        
        # NEU: Prüfe ob TS bereits läuft
        if self.is_teamspeak_running():
            self.log("ℹ️ TeamSpeak läuft bereits - überspringe Start")
            self.ts_started_by_launcher = False
            return True
        
        if self.ts_path and self.ts_path.exists():
            try:
                self.log(f"Starte TeamSpeak: {self.ts_path}")
                # WICHTIG: shell=True für TeamSpeak (sonst startet es nicht)
                subprocess.Popen(
                    str(self.ts_path),
                    shell=True,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
                self.ts_started_by_launcher = True  # NEU: Flag setzen
                self.log("✓ TeamSpeak gestartet!")
                # Status nach kurzer Zeit aktualisieren (grün)
                import time
                time.sleep(2)
                self.root.after(0, self.update_ts_status_label)
                return True
            except Exception as e:
                error_msg = f"TeamSpeak-Start fehlgeschlagen:\n{str(e)}"
                self.log(f"✗ {error_msg}")
                messagebox.showerror("TeamSpeak Fehler", error_msg)
                return False
        else:
            error_msg = f"TeamSpeak nicht gefunden!\nPfad: {self.ts_path}"
            self.log(f"✗ {error_msg}")
            messagebox.showerror("TeamSpeak Fehler", error_msg)
            return False
    
    def update_ts_status_label(self):
        """Aktualisiert das TS Status Label (grün wenn läuft)"""
        ts_running = self.is_teamspeak_running()
        if ts_running:
            self.ts_status_label.config(
                text="TeamSpeak: ✓ Gestartet",
                fg=COLORS['success_bright']
            )
        else:
            ts_status = "✗ Gefunden aber NICHT gestartet!" if self.ts_path else "✗ Nicht gefunden"
            ts_color = COLORS['error'] if self.ts_path else COLORS['text_muted']
            self.ts_status_label.config(
                text=f"TeamSpeak: {ts_status}",
                fg=ts_color
            )
    
    def connect_teamspeak_to_crimsonveil(self):
        """Verbindet TeamSpeak direkt mit CrimsonVeil TS Server (ohne Browser)"""
        import subprocess
        from tkinter import messagebox
        
        # WICHTIG: Keine Verbindung wenn TS schon läuft (egal wer gestartet hat)
        if self.is_teamspeak_running():
            self.log("ℹ️ TS-Verbindung übersprungen (bereits verbunden/läuft)")
            return True
        
        # NEU: Nur verbinden wenn TS vom Launcher gestartet wurde
        if not self.ts_started_by_launcher:
            self.log("ℹ️ TS-Verbindung übersprungen (TS läuft bereits)")
            return True
        
        # CrimsonVeil TS Server
        ts_ip = "185.45.149.40"
        ts_port = "9987"  # Standard TS3 Port
        
        # Username aus dem Textfeld holen
        username = self.ts_username_var.get().strip()
        if not username:
            username = "CrimsonVeil User"  # Fallback
        
        # ts3server:// Protokoll URL für direkten TS-Client Start
        ts_url = f"ts3server://{ts_ip}?port={ts_port}&nickname={username}"
        
        self.log(f"🔗 Verbinde TS mit CrimsonVeil...")
        self.log(f"   Server: {ts_ip}:{ts_port}")
        self.log(f"   Nickname: {username}")
        
        try:
            # NEU: Nur verbinden wenn TS vom Launcher gestartet wurde
            if self.ts_path and self.ts_path.exists():
                self.log(f"   Starte TS mit Verbindung...")
                subprocess.Popen(
                    [str(self.ts_path), ts_url],
                    shell=True,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
                # Status aktualisieren
                self.root.after(2000, self.update_ts_status_label)
                self.log("✓ TS Verbindung geöffnet!")
                return True
            else:
                self.log("✗ TS nicht gefunden!")
                messagebox.showerror(
                    "TeamSpeak Fehler", 
                    "TeamSpeak wurde nicht gefunden.\n"
                    "Bitte installiere TeamSpeak 3 manuell."
                )
                return False
        except Exception as e:
            self.log(f"✗ TS Connect fehlgeschlagen: {str(e)}")
            messagebox.showerror("TeamSpeak Fehler", f"Verbindung fehlgeschlagen:\n{str(e)}")
            return False
    
    def install_redm(self):
        """Downloadet und installiert RedM vollautomatisch"""
        from pathlib import Path
        import tempfile
        
        self.log("═══ REDM AUTO-INSTALLATION ═══")
        
        # Prüfe ob RedM bereits installiert ist
        if self.redm_path and self.redm_path.exists():
            self.log("✓ RedM ist bereits installiert!")
            return True
        
        # RedM direkter Download Link (RedM Launcher)
        redm_download_url = "https://runtime.fivem.net/redm/RedM.exe"
        
        self.log("Starte automatische RedM Installation...")
        self.log(f"   Download von: {redm_download_url}")
        
        try:
            # Temporären Download-Ordner erstellen
            temp_dir = tempfile.gettempdir()
            redm_installer = Path(temp_dir) / "RedM.exe"
            
            # RedM Launcher herunterladen
            self.log("   Lade RedM Launcher herunter...")
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            req = urllib.request.Request(redm_download_url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=60) as response:
                with open(redm_installer, 'wb') as f:
                    f.write(response.read())
            
            self.log(f"   ✓ Download abgeschlossen: {redm_installer}")
            
            # RedM Launcher starten (automatische Installation)
            self.log("   Starte RedM Installation...")
            subprocess.Popen(
                str(redm_installer),
                shell=True,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            self.log("   Der RedM Launcher wurde gestartet. Bitte warte bis die Installation abgeschlossen ist.")
            
            # Erneut prüfen
            self.redm_path = self.find_redm()
            if self.redm_path:
                self.log("✓ RedM Installation erfolgreich erkannt!")
                # Installer aufräumen
                try:
                    redm_installer.unlink()
                except:
                    pass
                return True
            else:
                self.log("⚠ RedM noch nicht installiert oder nicht im Standardpfad")
                return False
        except Exception as e:
            self.log(f"✗ RedM Installation Fehler: {str(e)}")
            self.log("   Bitte lade RedM manuell herunter von:")
            self.log("   https://redm.net/")
            return False
    
    def install_fivem(self):
        """Downloadet und installiert FiveM"""
        from pathlib import Path
        import tempfile
        
        self.log("═══ FIVEM AUTO-INSTALLATION ═══")
        
        if self.fivem_path and self.fivem_path.exists():
            self.log("✓ FiveM ist bereits installiert!")
            return True
        
        fivem_download_url = "https://runtime.fivem.net/client/FiveM.exe"
        self.log("Starte automatische FiveM Installation...")
        self.log(f"   Download von: {fivem_download_url}")
        
        try:
            temp_dir = tempfile.gettempdir()
            fivem_installer = Path(temp_dir) / "FiveM.exe"
            
            self.log("   Lade FiveM Installer herunter...")
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            req = urllib.request.Request(fivem_download_url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=120) as response:
                with open(fivem_installer, 'wb') as f:
                    f.write(response.read())
            
            self.log(f"   ✓ Download abgeschlossen: {fivem_installer}")
            self.log("   Starte FiveM Installation...")
            self.log("   Hinweis: Der FiveM Installer benötigt deine Interaktion")
            self.log("   (GTA V Pfad bestätigen, License Agreement akzeptieren).")
            subprocess.Popen(
                str(fivem_installer),
                shell=True,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            self.log("   Der FiveM Installer wurde gestartet. Bitte schließe die Installation ab.")
            
            # Nach einer Weil prüfen, ob FiveM installiert wurde
            import time
            time.sleep(5)
            self.fivem_path = self.find_fivem()
            if self.fivem_path:
                self.log("✓ FiveM Installation erfolgreich erkannt!")
                try:
                    fivem_installer.unlink()
                except:
                    pass
                return True
            else:
                self.log("⚠ FiveM noch nicht installiert oder nicht im Standardpfad")
                self.log("   Bitte schließe den Installer ab und starte den Launcher erneut.")
                return False
                
        except Exception as e:
            self.log(f"✗ FiveM Installation Fehler: {str(e)}")
            self.log("   Bitte lade FiveM manuell herunter von:")
            self.log("   https://fivem.net/")
            return False
    
    def is_admin(self):
        """Prüft ob das Programm mit Admin-Rechten läuft"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    def run_as_admin(self, cmd, params=None):
        """Führt einen Befehl mit Admin-Rechten aus"""
        if params is None:
            params = ""
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", cmd, params, None, 1)
            return True
        except Exception as e:
            self.log(f"✗ Admin-Ausführung fehlgeschlagen: {str(e)}")
            return False
    
    def download_file(self, url, destination, description="Datei"):
        """Hilfsfunktion zum Herunterladen einer Datei mit Fortschritt"""
        try:
            self.log(f"   Lade {description} herunter...")
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            req = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=120) as response:
                total_size = int(response.headers.get('Content-Length', 0))
                downloaded = 0
                chunk_size = 8192
                
                with open(destination, 'wb') as f:
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            if downloaded % (chunk_size * 10) == 0:  # Nur alle 10 chunks loggen
                                self.log(f"   ... {percent:.1f}% geladen")
            
            self.log(f"   ✓ {description} heruntergeladen")
            return True
        except Exception as e:
            self.log(f"   ✗ Download fehlgeschlagen: {str(e)}")
            return False
    
    def install_teamspeak_only(self):
        """Installiert nur TeamSpeak 3 (ohne SaltyChat)"""
        import tempfile
        
        self.log("═══ TEAMSPEAK 3 AUTO-INSTALLATION ═══")
        
        # Prüfe ob TS3 bereits installiert ist
        if self.ts_path and self.ts_path.exists():
            self.log("✓ TeamSpeak 3 ist bereits installiert")
            return True
        
        # TS3 Client direkter Download (64-bit)
        ts3_url = "https://files.teamspeak-services.com/releases/client/3.6.2/TeamSpeak3-Client-win64-3.6.2.exe"
        
        try:
            temp_dir = Path(tempfile.gettempdir())
            ts3_installer = temp_dir / "TS3_Setup.exe"
            
            # TS3 herunterladen
            if not self.download_file(ts3_url, ts3_installer, "TeamSpeak 3 Client"):
                raise Exception("TS3 Download fehlgeschlagen")
            
            self.log("   Installiere TS3 (silent)...")
            
            # Silent Installation mit Admin-Rechten
            install_cmd = str(ts3_installer)
            install_args = "/S"
            
            # Mit Admin-Rechten ausführen
            if not self.is_admin():
                self.log("   Fordere Admin-Rechte an...")
                self.run_as_admin(install_cmd, install_args)
                self.log("   Installation läuft - bitte bestätige die Admin-Anfrage.")
            else:
                output = subprocess.check_output('tasklist', shell=True).decode(errors='replace')
                subprocess.run([install_cmd, install_args], check=True, timeout=120)
            
            # Warte kurz und prüfe erneut
            import time
            time.sleep(3)
            self.ts_path = self.find_teamspeak()
            
            if self.ts_path:
                self.log("✓ TeamSpeak 3 erfolgreich installiert!")
                # Installer aufräumen
                try:
                    ts3_installer.unlink()
                except:
                    pass
                return True
            else:
                self.log("⚠ TS3 Installation läuft noch oder Pfad nicht gefunden")
                return False
                
        except Exception as e:
            self.log(f"✗ TS3 Installation Fehler: {str(e)}")
            self.log("   Bitte installiere TeamSpeak 3 manuell von:")
            self.log("   https://www.teamspeak.com/en/downloads/")
            return False
    
    def install_saltychat_only(self):
        """Installiert nur SaltyChat Plugin (TS3 muss bereits installiert sein)"""
        from tkinter import messagebox
        import tempfile
        
        self.log("═══ SALTYCHAT PLUGIN AUTO-INSTALLATION ═══")
        
        # Prüfe ob TS3 installiert ist
        if not self.ts_path or not self.ts_path.exists():
            self.log("✗ TeamSpeak 3 nicht gefunden! SaltyChat kann nicht installiert werden.")
            return False
        
        try:
            # Finde TS3 Plugins Ordner
            ts_folder = self.ts_path.parent
            plugins_folder = ts_folder / "plugins"
            
            # Erstelle plugins Ordner falls nicht existiert
            plugins_folder.mkdir(parents=True, exist_ok=True)
            
            # SaltyChat GitHub API für neueste Release
            api_url = "https://api.github.com/repos/v10networkscom/saltychat-fivem/releases/latest"
            
            self.log("   Prüfe neueste SaltyChat Version...")
            headers = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
            req = urllib.request.Request(api_url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                release_data = json.loads(response.read().decode())
                
                # Suche nach saltychat.zip Asset
                download_url = None
                for asset in release_data.get('assets', []):
                    if 'saltychat' in asset['name'].lower() and asset['name'].endswith('.zip'):
                        download_url = asset['browser_download_url']
                        break
                
                if not download_url:
                    # Fallback: Suche nach teamspeak plugin
                    for asset in release_data.get('assets', []):
                        if 'teamspeak' in asset['name'].lower() or 'plugin' in asset['name'].lower():
                            download_url = asset['browser_download_url']
                            break
            
            if download_url:
                temp_dir = Path(tempfile.gettempdir())
                salty_zip = temp_dir / "saltychat.zip"
                
                # SaltyChat herunterladen
                if self.download_file(download_url, salty_zip, "SaltyChat Plugin"):
                    self.log("   Entpacke SaltyChat...")
                    
                    # Zip entpacken
                    with zipfile.ZipFile(salty_zip, 'r') as zip_ref:
                        zip_ref.extractall(plugins_folder)
                    
                    self.log(f"   ✓ SaltyChat entpackt nach: {plugins_folder}")
                    
                    # Aufräumen
                    try:
                        salty_zip.unlink()
                    except:
                        pass
                    
                    self.log("✓ SaltyChat Plugin erfolgreich installiert!")
                    self.log("   → Starte TeamSpeak neu um das Plugin zu laden")
                    return True
            else:
                self.log("⚠ Kein SaltyChat Download-Link gefunden")
                raise Exception("Kein Download gefunden")
                
        except Exception as e:
            self.log(f"✗ SaltyChat Installation Fehler: {str(e)}")
            self.log("   Bitte prüfe die GitHub Releases Seite manuell:")
            self.log("   https://github.com/v10networkscom/saltychat-fivem/releases")
            return False
    
    def install_teamspeak_with_saltychat(self):
        """Vollautomatische Installation von TS3 + SaltyChat (alte kombinierte Methode)"""
        # Installiere TS3
        ts_installed = self.install_teamspeak_only()
        
        # Installiere SaltyChat (nur wenn TS3 installiert ist)
        if ts_installed or (self.ts_path and self.ts_path.exists()):
            self.install_saltychat_only()
        
        return ts_installed
    
    def get_server_status(self):
        """Prüft den Status des aktuell gewählten Servers"""
        import urllib.request
        import json
        
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
        if not server:
            return {'online': False, 'players': 0, 'max_players': 0, 'port': None}
        
        server_ip = server['host']
        ports = [server.get('info_port'), server.get('port'), 30120, 40120]
        ports = [p for p in ports if p]
        
        for port in set(ports):
            try:
                url = f"http://{server_ip}:{port}/info.json"
                req = urllib.request.Request(url)
                with urllib.request.urlopen(req, timeout=3) as response:
                    data = json.loads(response.read().decode())
                    return {
                        'online': True,
                        'port': port,
                        'players': data.get('clients', 0),
                        'max_players': data.get('sv_maxclients', 64),
                        'server_name': data.get('vars', {}).get('sv_projectName', 'Unknown'),
                        'game_type': data.get('vars', {}).get('gametype', 'Unknown')
                    }
            except Exception as e:
                continue
        
        return {'online': False, 'players': 0, 'max_players': 0, 'port': None}
    
    def join_crimsonveil(self):
        """Öffnet das Spiel (RedM oder FiveM) mit dem aktuell gewählten Server"""
        import subprocess
        import webbrowser
        import os
        
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        
        server_status = self.get_server_status()
        
        if not server_status['online']:
            self.log("✗ Server ist OFFLINE - Verbindung nicht möglich!")
            return False
        
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        selected_server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
        if not selected_server:
            self.log("✗ Kein Server ausgewählt")
            return False
        
        port = server_status['port']
        host = selected_server['host']
        connect_url = f"fivem://connect/{host}:{port}" if mode == 'fivem' else f"redm://connect/{host}:{port}"
        
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        self.log(f"🎮 Verbinde mit {selected_server['name']} ({game_label})...")
        self.log(f"   URL: {connect_url}")
        
        try:
            if mode == 'fivem':
                fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
                if fivem_path and fivem_path.exists():
                    self.log(f"   Starte: {fivem_path}")
                    subprocess.Popen(
                        [str(fivem_path), f"+connect {host}:{port}"],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ FiveM gestartet + Connect zu {host}:{port}")
                else:
                    self.log("   Verwende fivem:// Protocol Handler...")
                    webbrowser.open(connect_url)
                    self.log("✓ Verbindung über Protocol Handler gestartet!")
                self.log("   FiveM sollte sich jetzt öffnen...")
            else:
                if self.redm_path and self.redm_path.exists():
                    self.log(f"   Starte: {self.redm_path}")
                    subprocess.Popen(
                        [str(self.redm_path), "+connect", f"{host}:{port}"],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ RedM gestartet + Connect zu {host}:{port}")
                else:
                    self.log("   Verwende redm:// Protocol Handler...")
                    webbrowser.open(connect_url)
                    self.log("✓ Verbindung über Protocol Handler gestartet!")
                self.log("   RedM sollte sich jetzt öffnen...")
            return True
        except Exception as e:
            self.log(f"✗ Fehler: {str(e)}")
            return False
    
    def direct_connect_to_server(self):
        """Direkte Verbindung zu einem Server via IP:Port"""
        server_input = self.direct_connect_var.get().strip()
        if not server_input:
            self.log("✗ Bitte Server-Adresse eingeben (z.B. 185.45.149.40:30120)")
            return
        
        # IP:Port validieren
        if ':' not in server_input:
            self.log("✗ Format ungültig! Bitte IP:Port eingeben (z.B. 185.45.149.40:30120)")
            return
        
        self.log(f"🎮 Direkt verbinden mit {server_input}...")
        
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        protocol = "fivem" if mode == 'fivem' else "redm"
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        
        try:
            if mode == 'fivem':
                fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
                if fivem_path and fivem_path.exists():
                    subprocess.Popen(
                        [str(fivem_path), "+connect", server_input],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ FiveM gestartet + Connect zu {server_input}")
                else:
                    connect_url = f"fivem://connect/{server_input}"
                    webbrowser.open(connect_url)
                    self.log(f"✓ Protocol Handler gestartet für {server_input}")
            else:
                if self.redm_path and self.redm_path.exists():
                    subprocess.Popen(
                        [str(self.redm_path), "+connect", server_input],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ RedM gestartet + Connect zu {server_input}")
                else:
                    connect_url = f"redm://connect/{server_input}"
                    webbrowser.open(connect_url)
                    self.log(f"✓ Protocol Handler gestartet für {server_input}")
        except Exception as e:
            self.log(f"✗ Fehler beim Verbinden: {str(e)}")
    
    def _get_server_display(self, server):
        mode = server.get('game_mode')
        if mode == 'fivem':
            return f"🎮 {server['name']}"
        elif mode == 'redm':
            return f"🐎 {server['name']}"
        return server['name']

    def _get_server_by_label(self, label):
        for s in SERVER_CONFIG:
            if self._get_server_display(s) == label:
                return s
        return None
    
    def open_server_list(self):
        """Öffnet die Serverliste im Browser"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        if mode in ('fivem', 'redm'):
            self.open_game_server_search()
        else:
            webbrowser.open("https://servers.redm.net/")
            self.log("🌐 Serverliste geöffnet: https://servers.redm.net/")
        self.log("   Tipp: Server anklicken → Adresse kopieren → Im Launcher einfügen")
    
    def open_game_server_search(self):
        """Öffnet den Server-Suchdialog für den aktuellen Spielmodus"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        search_window = tk.Toplevel(self.root)
        search_window.title("Server suchen")
        search_window.geometry("900x600")
        search_window.configure(bg=COLORS['bg_dark'])
        search_window.transient(self.root)
        search_window.grab_set()
        
        top_frame = tk.Frame(search_window, bg=COLORS['bg_panel'])
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        tk.Label(
            top_frame,
            text=f"🔎 {game_label} Server suchen:",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_primary'],
            font=('Arial', 12, 'bold')
        ).pack(side=tk.LEFT)
        
        self.game_search_var = tk.StringVar()
        search_entry = ttk.Entry(top_frame, textvariable=self.game_search_var, font=('Arial', 11), width=40)
        search_entry.pack(side=tk.LEFT, padx=10)
        search_entry.bind('<KeyRelease>', lambda e: self._filter_game_servers())
        
        search_btn = tk.Button(top_frame, text="Suchen", bg=COLORS['crimson'], fg=COLORS['text_light'], cursor='hand2', command=self._filter_game_servers)
        search_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        status_label = tk.Label(top_frame, text="Lade alle Server...", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'])
        status_label.pack(side=tk.LEFT, padx=10)
        
        tree_frame = tk.Frame(search_window, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('name', 'players', 'connect')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        tree.heading('name', text='Server')
        tree.heading('players', text='Spieler')
        tree.heading('connect', text='Adresse')
        tree.column('name', width=500)
        tree.column('players', width=80, anchor=tk.CENTER)
        tree.column('connect', width=180, anchor=tk.CENTER)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=scrollbar.set)
        
        btn_frame = tk.Frame(search_window, bg=COLORS['bg_panel'])
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        add_btn = tk.Button(btn_frame, text="➕ Auswahl hinzufügen", bg=COLORS['crimson'], fg=COLORS['text_light'], cursor='hand2', command=lambda: self._add_game_server_from_search(tree, mode))
        add_btn.pack(side=tk.RIGHT)
        
        self._game_server_tree = tree
        self._game_search_status = status_label
        self._game_all_servers = []
        self._game_mode = mode
        
        threading.Thread(target=self._load_game_server_list, daemon=True).start()
    
    def _load_game_server_list(self):
        try:
            servers = self._fetch_game_servers()
            self._game_all_servers = servers
            self.root.after(0, lambda: self._populate_game_tree(servers))
            total = len(servers)
            shown = min(total, 2000)
            self.root.after(0, lambda: self._game_search_status.config(text=f"{shown} von {total} Servern geladen - Tippe zum Suchen"))
        except Exception as e:
            self.root.after(0, lambda text=str(e): self._game_search_status.config(text=f"Fehler: {text}", fg=COLORS['error']))
    
    def _populate_game_tree(self, servers):
        tree = getattr(self, '_game_server_tree', None)
        if not tree:
            return
        tree.delete(*tree.get_children())
        for s in servers[:2000]:
            tree.insert('', tk.END, values=(s['hostname'], f"{s['clients']}/{s['max_clients']}", s['connect'][0] if s['connect'] else ''))
    
    def _filter_game_servers(self):
        query = getattr(self, 'game_search_var', tk.StringVar()).get().lower()
        filtered = [s for s in self._game_all_servers if query in s['hostname'].lower() or query in s.get('gametype', '').lower()]
        self.root.after(0, lambda: self._populate_game_tree(filtered))
        status = getattr(self, '_game_search_status', None)
        if status:
            shown = min(len(filtered), 2000)
            total = len(filtered)
            self.root.after(0, lambda: status.config(text=f"{shown} von {total} Ergebnissen"))
    
    def _add_game_server_from_search(self, tree, mode):
        selected = tree.selection()
        if not selected:
            messagebox.showinfo("Hinweis", "Bitte wähle einen Server aus der Liste.", parent=self.root)
            return
        item = selected[0]
        values = tree.item(item, 'values')
        name = values[0]
        connect = values[2]
        if not connect:
            messagebox.showinfo("Hinweis", "Server hat keine Connect-Adresse.", parent=self.root)
            return
        host, _, port = connect.partition(':')
        port = int(port) if port.isdigit() else 30120
        server = {'name': name, 'host': host, 'port': port, 'info_port': port, 'max_players': 64, 'game_mode': mode}
        if server not in SERVER_CONFIG:
            SERVER_CONFIG.append(server)
            save_config({'servers': SERVER_CONFIG, **LAUNCHER_CONFIG})
            game_label = "FiveM" if mode == 'fivem' else "RedM"
            self.log(f"✓ {game_label} Server hinzugefügt: {name} ({connect})")
            messagebox.showinfo("Hinweis", f"Server hinzugefügt:\n{name}\n{connect}", parent=self.root)
            if hasattr(self, 'server_combo'):
                self.server_combo.config(values=[self._get_server_display(s) for s in SERVER_CONFIG])
                self.server_combo.set(self._get_server_display(server))
                self.update_server_status()
        else:
            messagebox.showinfo("Hinweis", "Server ist bereits vorhanden.", parent=self.root)
    
    def _fetch_game_servers(self):
        import os
        import tempfile
        import grpc_tools.protoc
        import importlib.util
        
        PLAYER_PROTO = '''
        syntax = "proto3";
        message Player { string name = 1; repeated string identifiers = 2; string endpoint = 3; int32 ping = 4; int32 id = 5; }
        message ServerData { int32 svMaxclients = 1; int32 clients = 2; int32 protocol = 3; string hostname = 4; string gametype = 5; string mapname = 6; repeated string resources = 8; string server = 9; repeated Player players = 10; int32 iconVersion = 11; map<string, string> vars = 12; bool enhancedHostSupport = 16; int32 upvotePower = 17; repeated string connectEndPoints = 18; int32 burstPower = 19; }
        message Server { string EndPoint = 1; ServerData Data = 2; }
        '''
        
        fd, proto_path = tempfile.mkstemp(suffix='.proto')
        with os.fdopen(fd, 'w') as f:
            f.write(PLAYER_PROTO)
        out_dir = tempfile.mkdtemp()
        grpc_tools.protoc.main([
            'grpc_tools.protoc',
            f'-I{tempfile.gettempdir()}',
            f'--python_out={out_dir}',
            proto_path,
        ])
        base = os.path.splitext(os.path.basename(proto_path))[0]
        module_name = base + '_pb2'
        spec = importlib.util.spec_from_file_location(module_name, os.path.join(out_dir, module_name + '.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        Server = mod.Server
        
        mode = getattr(self, '_game_mode', getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get())
        allowed_gamenames = ['gta5', 'gta5enhanced'] if mode == 'fivem' else ['rdr3']
        
        req = urllib.request.Request(
            'https://frontend.cfx-services.net/api/servers/streamRedir/',
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
                'Origin': 'https://servers.fivem.net',
                'Referer': 'https://servers.fivem.net/',
                'Accept': '*/*',
            }
        )
        r = urllib.request.urlopen(req, timeout=30)
        servers = []
        for _ in range(50000):
            hdr = r.read(4)
            if len(hdr) < 4:
                break
            length = struct.unpack('<I', hdr)[0]
            msg = Server.FromString(r.read(length))
            data = msg.Data
            if data.vars.get('gamename') not in allowed_gamenames:
                continue
            servers.append({
                'endpoint': msg.EndPoint,
                'hostname': data.hostname,
                'clients': data.clients,
                'max_clients': data.svMaxclients,
                'gametype': data.gametype,
                'mapname': data.mapname,
                'connect': list(data.connectEndPoints),
                'players': [p.name for p in data.players],
            })
        return servers
    
    def find_redm(self):
        """Findet den RedM-Client UND den Launcher"""
        from pathlib import Path
        import os
        
        self.redm_path = None
        self.launcher_path = None
        
        # RedM Pfade
        redm_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "RedM" / "RedM.exe",
            Path(os.environ.get('LOCALAPPDATA', '')) / "RedM" / "RedM.app" / "RedM.exe",
        ]
        
        # Launcher Pfade
        launcher_paths = [
            Path("C:/") / "Program Files" / "Rockstar Games" / "Launcher" / "Launcher.exe",
            Path("C:/") / "Program Files (x86)" / "Rockstar Games" / "Launcher" / "Launcher.exe",
        ]
        
        for path in redm_paths:
            if path.exists():
                self.redm_path = path
                break
        
        for path in launcher_paths:
            if path.exists():
                self.launcher_path = path
                break
        
        return self.redm_path
    
    def find_fivem(self):
        """Findet den FiveM-Client"""
        from pathlib import Path
        import os
        
        self.fivem_path = None
        
        fivem_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "FiveM.exe",
            Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "FiveM Application Data" / "FiveM.exe",
            Path("C:/") / "Program Files" / "FiveM" / "FiveM.exe",
            Path("C:/") / "Program Files (x86)" / "FiveM" / "FiveM.exe",
        ]
        
        for path in fivem_paths:
            if path.exists():
                self.fivem_path = path
                break
        
        return self.fivem_path
    
    def scan_cache(self):
        """Scannt die Cache-Ordner"""
        self.log("Scanne Cache...")
        
        total = 0
        found_folders = 0
        
        for folder_info in CACHE_FOLDERS:
            folder_id = folder_info['id']
            folder_path = CACHE_PATH / folder_id
            if folder_path.exists():
                found_folders += 1
                size = get_folder_size(folder_path)
                self.cache_sizes[folder_id] = size
                total += size
                
                if size > 0:
                    self.cache_labels[folder_id].config(
                        text=format_size(size),
                        fg=COLORS['text_secondary']
                    )
                    self.log(f"  {folder_id}/: {format_size(size)}")
                else:
                    self.cache_labels[folder_id].config(
                        text="0.00 MB",
                        fg=COLORS['text_muted']
                    )
            else:
                self.cache_sizes[folder_id] = 0
                self.cache_labels[folder_id].config(
                    text="—",
                    fg=COLORS['text_muted']
                )
        
        self.total_size = total
        self.total_label.config(text=format_size(total))
        
        if total > 0:
            self.log(f"Total: {format_size(total)}")
        elif found_folders > 0:
            self.log(f"{found_folders} Ordner gefunden, aber leer")
        else:
            self.log("Cache-Ordner nicht vorhanden (ist OK!)")
    
    def check_redm_status_loop(self):
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        running = False
        try:
            output = subprocess.check_output('tasklist', shell=True).decode()
            if mode == 'fivem':
                running = "FiveM.exe" in output or "fivem.exe" in output
            else:
                running = "redm.exe" in output.lower()
        except:
            pass
        
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        start_text = t('start_rp', f'STARTE {game_label}!')
        active_text = t('cowboy_active', f'{game_label.upper()} IST AKTIV!')
        if running:
            self.start_btn.config(
                bg=COLORS['success'],
                fg=COLORS['text_light'],
                text=active_text,
                state=tk.DISABLED
            )
            self.keep_cache_btn.config(
                bg=COLORS['success'],
                fg=COLORS['text_light'],
                text=active_text,
                state=tk.DISABLED
            )
        else:
            self.start_btn.config(
                bg=COLORS['crimson'],
                fg=COLORS['text_light'],
                text=start_text,
                state=tk.NORMAL
            )
            self.keep_cache_btn.config(
                bg=COLORS['bg_card'],
                fg=COLORS['text_primary'],
                text=t('start_with_cache', 'MIT CACHE'),
                state=tk.NORMAL
            )
        self.root.after(5000, self.check_redm_status_loop)
    
    def toggle_conceal(self):
        self.launcher_concealed = not getattr(self, 'launcher_concealed', False)
        panels = ['ts', 'cache', 'options', 'server', 'log']
        for p in panels:
            content_frame = getattr(self, f"{p}_content", None)
            header_label = getattr(self, f"{p}_header_label", None)
            if content_frame and header_label:
                if self.launcher_concealed:
                    content_frame.pack_forget()
                    header_label.config(text=header_label.cget("text").replace("▼", "▶"))
                else:
                    content_frame.pack(fill=tk.X)
                    header_label.config(text=header_label.cget("text").replace("▶", "▼"))
        self.adjust_window_height()
        if hasattr(self, 'hide_all_btn'):
            if self.launcher_concealed:
                self.hide_all_btn.config(
                    text=t('launcher_unconceal', 'Launcher entschleiern!'),
                    bg=COLORS['success']
                )
            else:
                self.hide_all_btn.config(
                    text=t('launcher_conceal', 'Launcher verschleiern!'),
                    bg=COLORS['crimson']
                )
    
    def initial_conceal_setup(self):
        self.launcher_concealed = True
        self.toggle_conceal()
        if hasattr(self, 'hide_all_btn'):
            self.hide_all_btn.config(
                text=t('launcher_unconceal', 'Launcher entschleiern!'),
                bg=COLORS['success']
            )
    
    def _on_game_mode_change(self):
        mode = self.game_mode_var.get()
        LAUNCHER_CONFIG['game_mode'] = mode
        save_config(LAUNCHER_CONFIG)
        self._rebuild_voice_plugin_ui()
        self._apply_voice_plugin_choice()
        if hasattr(self, 'server_label'):
            self.server_label.config(text="FiveM Server:" if mode == 'fivem' else "Server:")
        if hasattr(self, 'ts_label') and hasattr(self, 'ts_combo'):
            if mode == 'fivem':
                self.ts_label.pack_forget()
                self.ts_combo.pack_forget()
            else:
                self.ts_label.pack(side=tk.LEFT)
                self.ts_combo.pack(side=tk.LEFT, padx=10)
        if hasattr(self, 'checkbox_install_redm_label'):
            if mode == 'fivem':
                self.checkbox_install_redm_label.pack_forget()
            else:
                self.checkbox_install_redm_label.pack(anchor=tk.W, pady=(5, 0))
        if hasattr(self, 'checkbox_install_ts_label'):
            if mode == 'fivem':
                self.checkbox_install_ts_label.pack_forget()
            else:
                self.checkbox_install_ts_label.pack(anchor=tk.W, pady=(5, 0))
        if hasattr(self, 'start_btn'):
            self.start_btn.config(text="🎮 STARTE FIVEM!" if mode == 'fivem' else "🎮 STARTE RP!")
        if hasattr(self, 'keep_cache_btn'):
            game_label = "MIT CACHE"  # Same text
            self.keep_cache_btn.config(text=game_label)
        if hasattr(self, 'client_status_label'):
            if mode == 'fivem':
                fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
                status = "✓ Gefunden" if fivem_path else "✗ Nicht gefunden"
                color = COLORS['success_bright'] if fivem_path else COLORS['error']
                self.client_status_label.config(text=f"FiveM: {status}", fg=color)
            else:
                redm_path = getattr(self, 'redm_path', None) or self.find_redm()
                status = "✓ Gefunden" if redm_path else "✗ Nicht gefunden"
                color = COLORS['success_bright'] if redm_path else COLORS['error']
                self.client_status_label.config(text=f"RedM: {status}", fg=color)
    
    def _rebuild_voice_plugin_ui(self):
        mode = self.game_mode_var.get()
        container = getattr(self, '_voice_plugin_container', None)
        if not container:
            return
        for child in container.winfo_children():
            child.destroy()
        if mode == 'redm':
            self._build_redm_voice_ui(container)
        else:
            self._build_fivem_voice_ui(container)
        container.update_idletasks()
    
    def _build_redm_voice_ui(self, parent):
        tk.Label(
            parent,
            text="🎤 TS Plugin beim Start:",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(anchor=tk.W)
        plugin_frame = tk.Frame(parent, bg=COLORS['bg_panel'])
        plugin_frame.pack(fill=tk.X, padx=(10, 0))
        for text, val in [("Keins", "none"), ("YACA", "yaca"), ("SaltyChat", "saltychat")]:
            tk.Radiobutton(
                plugin_frame, text=text,
                variable=self.active_voice_plugin, value=val,
                bg=COLORS['bg_panel'], fg=COLORS['text_secondary'],
                selectcolor=COLORS['bg_card'],
                activebackground=COLORS['bg_panel'],
                activeforeground=COLORS['text_primary'],
                font=('Arial', 10)
            ).pack(side=tk.LEFT, padx=(0, 15))
        map_frame = tk.Frame(parent, bg=COLORS['bg_panel'])
        map_frame.pack(fill=tk.X, pady=(10, 0))
        tk.Label(
            map_frame, text="🔗 TS-Server → Plugin-Zuordnung:",
            bg=COLORS['bg_panel'], fg=COLORS['text_secondary'],
            font=('Arial', 9, 'bold')
        ).pack(anchor=tk.W)
        self.voice_map_listbox = tk.Listbox(
            map_frame, bg=COLORS['bg_card'], fg=COLORS['text_primary'],
            font=('Arial', 9), height=4,
            selectbackground=COLORS['crimson'],
            selectforeground=COLORS['text_light']
        )
        self.voice_map_listbox.pack(fill=tk.X, pady=(5, 0))
        self.voice_map_listbox.bind('<Double-Button-1>', self.edit_voice_plugin_mapping)
        map_btn_frame = tk.Frame(map_frame, bg=COLORS['bg_panel'])
        map_btn_frame.pack(fill=tk.X, pady=(5, 0))
        tk.Button(map_btn_frame, text="+ Hinzufügen", bg=COLORS['bg_card'],
                  fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2',
                  command=self.add_voice_plugin_mapping).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(map_btn_frame, text="✕ Entfernen", bg=COLORS['bg_card'],
                  fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2',
                  command=self.remove_voice_plugin_mapping).pack(side=tk.LEFT)
        self.refresh_voice_plugin_map()
    
    def _build_fivem_voice_ui(self, parent):
        tk.Label(
            parent,
            text="🎤 Voice-System beim Start:",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        ).pack(anchor=tk.W)
        plugin_frame = tk.Frame(parent, bg=COLORS['bg_panel'])
        plugin_frame.pack(fill=tk.X, padx=(10, 0))
        for text, val in [("Keins", "none"), ("Mumble", "mumble"), ("SaltyChat (FiveM)", "saltychat_fivem")]:
            tk.Radiobutton(
                plugin_frame, text=text,
                variable=self.active_voice_plugin, value=val,
                bg=COLORS['bg_panel'], fg=COLORS['text_secondary'],
                selectcolor=COLORS['bg_card'],
                activebackground=COLORS['bg_panel'],
                activeforeground=COLORS['text_primary'],
                font=('Arial', 10)
            ).pack(side=tk.LEFT, padx=(0, 15))
        map_frame = tk.Frame(parent, bg=COLORS['bg_panel'])
        map_frame.pack(fill=tk.X, pady=(10, 0))
        tk.Label(
            map_frame, text="🔗 FiveM-Server → Voice-Zuordnung:",
            bg=COLORS['bg_panel'], fg=COLORS['text_secondary'],
            font=('Arial', 9, 'bold')
        ).pack(anchor=tk.W)
        self.voice_map_listbox = tk.Listbox(
            map_frame, bg=COLORS['bg_card'], fg=COLORS['text_primary'],
            font=('Arial', 9), height=4,
            selectbackground=COLORS['crimson'],
            selectforeground=COLORS['text_light']
        )
        self.voice_map_listbox.pack(fill=tk.X, pady=(5, 0))
        self.voice_map_listbox.bind('<Double-Button-1>', self.edit_voice_plugin_mapping)
        map_btn_frame = tk.Frame(map_frame, bg=COLORS['bg_panel'])
        map_btn_frame.pack(fill=tk.X, pady=(5, 0))
        tk.Button(map_btn_frame, text="+ Hinzufügen", bg=COLORS['bg_card'],
                  fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2',
                  command=self.add_voice_plugin_mapping).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(map_btn_frame, text="✕ Entfernen", bg=COLORS['bg_card'],
                  fg=COLORS['text_primary'], font=('Arial', 8), cursor='hand2',
                  command=self.remove_voice_plugin_mapping).pack(side=tk.LEFT)
        self.refresh_voice_plugin_map()
    
    def adjust_window_height(self):
        try:
            self.root.update_idletasks()
        except:
            pass
    
    def animate_progress_dots(self):
        if not hasattr(self, 'progress_dots') or not self.progress_dots:
            return
        current = getattr(self, 'progress_dot_index', 0)
        for i, dot in enumerate(self.progress_dots):
            if i == current:
                dot.config(bg=COLORS['crimson_bright'])
            elif i == (current - 1) % len(self.progress_dots):
                dot.config(bg=COLORS['crimson'])
            else:
                dot.config(bg=COLORS['border'])
        self.progress_dot_index = (current + 1) % len(self.progress_dots)
        self.root.after(120, self.animate_progress_dots)
    
    def clear_cache(self):
        """Löscht den Cache"""
        self.start_btn.config(bg=COLORS['success'], text="⏳ WIRD GELOSCHT...", state=tk.DISABLED)
        self.refresh_canvas.unbind('<Button-1>')
        
        thread = threading.Thread(target=self._clear_cache_thread)
        thread.daemon = True
        thread.start()
    
    def _clear_cache_thread(self):
        """Thread-Funktion zum Löschen (Selektiv)"""
        try:
            deleted_count = 0
            skipped_count = 0
            
            self.log("═" * 40)
            self.log("CACHE-LÖSCHUNG GESTARTET (Selektiv)")
            
            for folder_info in CACHE_FOLDERS:
                folder_id = folder_info['id']
                folder_path = CACHE_PATH / folder_id
                
                # Prüfe ob Ordner ausgewählt ist
                if not self.cache_vars.get(folder_id, tk.BooleanVar(value=True)).get():
                    self.log(f"- {folder_id}/ übersprungen (nicht ausgewählt)")
                    skipped_count += 1
                    continue
                
                if folder_path.exists():
                    try:
                        size = get_folder_size(folder_path)
                        shutil.rmtree(folder_path)
                        deleted_count += 1
                        self.log(f"✓ {folder_id}/ gelöscht ({format_size(size)})")
                    except Exception as e:
                        self.log(f"✗ Fehler: {folder_id} - {str(e)}")
                else:
                    self.log(f"- {folder_id}/ nicht vorhanden")
            
            self.log("═" * 40)
            
            if deleted_count > 0:
                self.log(f"✓ {deleted_count} Ordner gelöscht!")
                self.root.after(0, self._on_clear_success)
            else:
                self.log("Nichts zu löschen - Cache ist bereits leer")
                self.root.after(0, self._on_clear_complete)
            
            # INSTALLATIONEN ZUERST (falls aktiviert und nicht vorhanden)
            if self.auto_install_redm_var.get() or self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get() or self.auto_install_fivem_var.get() or self.auto_install_mumble_var.get():
                self.log("═══ INSTALLATIONEN PRÜFEN ═══")
                
                mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
                
                if mode == 'fivem':
                    # FiveM installieren falls nicht vorhanden
                    if self.auto_install_fivem_var.get():
                        fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
                        if not fivem_path or not fivem_path.exists():
                            self.install_fivem()
                            self.fivem_path = self.find_fivem()
                        else:
                            self.log("✓ FiveM ist bereits installiert")
                    
                    # Mumble installieren
                    if self.auto_install_mumble_var.get():
                        mumble_paths = [
                            Path(os.environ.get('LOCALAPPDATA', '')) / "Mumble" / "mumble.exe",
                            Path("C:/") / "Program Files" / "Mumble" / "mumble.exe",
                        ]
                        if not any(p.exists() for p in mumble_paths):
                            self.log("⚠ Mumble nicht gefunden - bitte manuell installieren von https://www.mumble.info/")
                        else:
                            self.log("✓ Mumble ist bereits installiert")
                else:
                    # RedM installieren falls nicht vorhanden
                    if self.auto_install_redm_var.get():
                        if not self.redm_path or not self.redm_path.exists():
                            self.install_redm()
                            self.redm_path = self.find_redm()  # Erneut prüfen
                        else:
                            self.log("✓ RedM ist bereits installiert")
                    
                    # TS3 + SaltyChat installieren (kombiniert oder separat)
                    if self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get():
                        ts_was_installed = self.ts_path and self.ts_path.exists()
                        
                        # TS3 installieren falls nicht vorhanden UND Checkbox aktiviert
                        if self.auto_install_ts_var.get() and not ts_was_installed:
                            self.install_teamspeak_only()
                            self.ts_path = self.find_teamspeak()  # Erneut prüfen
                            ts_was_installed = self.ts_path and self.ts_path.exists()
                        elif ts_was_installed:
                            self.log("✓ TeamSpeak 3 ist bereits installiert")
                        
                        # SaltyChat installieren (auch wenn TS3 schon da ist)
                        if self.auto_install_saltychat_var.get():
                            if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                                self.install_saltychat_only()
                    
                    # YACA separat installieren
                    if getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get():
                        ts_was_installed = self.ts_path and self.ts_path.exists()
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            if hasattr(self, 'install_yaca_only'): self.install_yaca_only()
                        else:
                            self.log("⚠ YACA kann nicht installiert werden - TS3 nicht gefunden")
                
                # Plugin-Aktivierung basierend auf Auswahl
                self._apply_voice_plugin_choice()
            
            # Start wird in _on_clear_complete / _on_clear_success durchgeführt
            
        except Exception as e:
            self.log(f"FEHLER: {str(e)}")
            self.root.after(0, self._on_clear_complete)
    
    def copy_log(self):
        """Kopiert den Log-Inhalt in die Zwischenablage"""
        try:
            log_content = self.log_text.get("1.0", tk.END)
            self.root.clipboard_clear()
            self.root.clipboard_append(log_content)
            self.log("Log in Zwischenablage kopiert")
        except Exception as e:
            self.log(f"Fehler beim Kopieren: {e}")
    
    def clear_log(self):
        """Leert den Log"""
        try:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete("1.0", tk.END)
            self.log_text.config(state=tk.DISABLED)
            self.log("Log geleert")
        except Exception as e:
            self.log(f"Fehler beim Leeren: {e}")
    
    def open_settings_folder(self):
        """Öffnet den Einstellungsordner"""
        try:
            settings_dir = Path.home() / ".zauberpoets"
            if not settings_dir.exists():
                settings_dir.mkdir(parents=True, exist_ok=True)
            os.startfile(str(settings_dir))
            self.log(f"Einstellungsordner geöffnet: {settings_dir}")
        except Exception as e:
            self.log(f"Fehler beim Öffnen des Einstellungsordners: {e}")
    
    def rescan_paths(self):
        """Scannt alle Pfade neu"""
        self.log("═══ PFADE NEU SCANNEN ═══")
        try:
            # RedM Pfad
            self.redm_path = self.find_redm()
            if self.redm_path:
                self.log(f"✓ RedM gefunden: {self.redm_path}")
                if hasattr(self, 'redm_path_label'):
                    self.redm_path_label.config(text=str(self.redm_path))
            else:
                self.log("✗ RedM nicht gefunden")
                if hasattr(self, 'redm_path_label'):
                    self.redm_path_label.config(text="Nicht gefunden", fg=COLORS['error'])
            
            # TeamSpeak Pfad
            self.ts_path = self.find_teamspeak()
            if self.ts_path:
                self.log(f"✓ TeamSpeak gefunden: {self.ts_path}")
                if hasattr(self, 'ts_path_label'):
                    self.ts_path_label.config(text=str(self.ts_path))
            else:
                self.log("✗ TeamSpeak nicht gefunden")
                if hasattr(self, 'ts_path_label'):
                    self.ts_path_label.config(text="Nicht gefunden", fg=COLORS['error'])
            
            # FiveM Pfad (wenn im FiveM Modus)
            if getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get() == 'fivem':
                self.fivem_path = self.find_fivem()
                if self.fivem_path:
                    self.log(f"✓ FiveM gefunden: {self.fivem_path}")
                else:
                    self.log("✗ FiveM nicht gefunden")
            
            # Statusanzeige aktualisieren
            self.update_ts_status()
            
            self.log("✓ Pfad-Scan abgeschlossen")
        except Exception as e:
            self.log(f"Fehler beim Pfad-Scan: {e}")
    
    def _on_clear_success(self):
        self.scan_cache()
        self.start_btn.config(bg=COLORS['success'], text="✓ CACHE GELOESCHT", state=tk.NORMAL)
        self.refresh_canvas.bind('<Button-1>', lambda e: self.scan_cache())
        
        self.root.after(3000, lambda: (
            self.start_btn.config(bg=COLORS['crimson'], text="🎮 STARTE FIVEM!" if getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get() == 'fivem' else "🎮 STARTE RP!")
        ))
    
    def _on_clear_complete(self):
        self.scan_cache()
        self.start_btn.config(bg=COLORS['success'], text="✓ CACHE GELOESCHT", state=tk.NORMAL)
        self.refresh_canvas.bind('<Button-1>', lambda e: self.scan_cache())
        
        # IMMER starten nach Cache-Löschung (der Button wurde geklickt!)
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        game_label = "FiveM" if mode == 'fivem' else "RedM"
        self.log(f"Starte {game_label} in 2 Sekunden...")
        if mode == 'fivem':
            self.root.after(2000, self._start_fivem)
        else:
            self.root.after(2000, self._start_redm)
    
    def _on_keep_cache_start(self):
        """Startet das Spiel nach Cache-beibehalten Flow"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        
        if mode == 'fivem':
            fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
            if self.auto_connect_var.get():
                self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                self.log("Verbinde direkt mit CrimsonVeil (FiveM)...")
                self.join_crimsonveil()
            elif fivem_path:
                self.log("═══ FIVEM START ═══")
                self.log("Starte FiveM...")
                self._start_fivem()
            else:
                self.log("✗ FiveM nicht gefunden!")
        else:
            import time
            
            # TeamSpeak starten (wenn aktiviert)
            if self.auto_ts_var.get():
                if not self.is_teamspeak_running():
                    self.log("═══ TEAMSPEAK START ═══")
                    self.log("TeamSpeak wird gestartet...")
                    ts_started = self.start_teamspeak()
                    if not ts_started:
                        self.log("⚠ TeamSpeak konnte nicht gestartet werden!")
                else:
                    self.log("✓ TeamSpeak läuft bereits")
                
                if self.auto_ts_connect_var.get() and self.ts_started_by_launcher:
                    self.log("═══ TS VERBINDEN ═══")
                    self.show_voice_plugin_warning()
                    self.log("Verbinde TeamSpeak mit CrimsonVeil...")
                    time.sleep(3)
                    self.connect_teamspeak_to_crimsonveil()
                elif self.auto_ts_connect_var.get() and not self.ts_started_by_launcher:
                    self.log("ℹ️ TS-Verbindung übersprungen (TS läuft bereits)")
            
            # Steam prüfen/starten (immer für RedM)
            if not self.is_steam_running():
                if self.auto_steam_var.get() or mode == 'redm':
                    self.log("═══ STEAM START ═══")
                    self.log("Steam wird gestartet (vor RedM)...")
                    steam_started = self.start_steam()
                    if not steam_started:
                        self.log("⚠ Steam konnte nicht gestartet werden!")
                        self.log("  Versuche RedM trotzdem zu starten...")
                else:
                    self.log("⚠ Steam läuft nicht - RedM könnte Probleme machen")
            else:
                self.log("✓ Steam läuft bereits")
            
            # IMMER RedM starten (oder direkt Connect)
            if self.redm_path:
                time.sleep(2)
                
                if self.auto_connect_var.get():
                    self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                    self.log("Verbinde direkt mit CrimsonVeil...")
                    self.join_crimsonveil()
                else:
                    self.log("═══ REDM START ═══")
                    self.log("Starte RedM...")
                    self._start_redm()
            else:
                self.log("✗ RedM nicht gefunden!")
    
    def _on_keep_cache_complete(self):
        """Callback wenn Cache-beibehalten Start fertig"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="✓ GESTARTET", state=tk.NORMAL)
        
        self.root.after(3000, lambda: (
            self.keep_cache_btn.config(bg=COLORS['bg_panel'], text="⚡ STARTE MIT CACHE")
        ))
    
    def start_without_cache_clear(self):
        """Startet alles ohne Cache zu löschen"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="⏳ STARTE...", state=tk.DISABLED)
        
        thread = threading.Thread(target=self._start_without_cache_thread)
        thread.daemon = True
        thread.start()
    
    def _start_without_cache_thread(self):
        """Thread-Funktion: Installationen prüfen, dann Start scheduled"""
        try:
            self.log("═" * 40)
            self.log("SCHNELLSTART - CACHE BEHALTEN")
            self.log("═" * 40)
            
            if self.auto_install_redm_var.get() or self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get() or self.auto_install_fivem_var.get() or self.auto_install_mumble_var.get():
                self.log("═══ INSTALLATIONEN PRÜFEN ═══")
                
                mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
                
                if mode == 'fivem':
                    if self.auto_install_fivem_var.get():
                        fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
                        if not fivem_path or not fivem_path.exists():
                            self.install_fivem()
                            self.fivem_path = self.find_fivem()
                        else:
                            self.log("✓ FiveM ist bereits installiert")
                    
                    if self.auto_install_mumble_var.get():
                        mumble_paths = [
                            Path(os.environ.get('LOCALAPPDATA', '')) / "Mumble" / "mumble.exe",
                            Path("C:/") / "Program Files" / "Mumble" / "mumble.exe",
                        ]
                        if not any(p.exists() for p in mumble_paths):
                            self.log("⚠ Mumble nicht gefunden - bitte manuell installieren von https://www.mumble.info/")
                        else:
                            self.log("✓ Mumble ist bereits installiert")
                else:
                    if self.auto_install_redm_var.get():
                        if not self.redm_path or not self.redm_path.exists():
                            self.install_redm()
                            self.redm_path = self.find_redm()
                        else:
                            self.log("✓ RedM ist bereits installiert")
                    
                    if self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get():
                        ts_was_installed = self.ts_path and self.ts_path.exists()
                        
                        if self.auto_install_ts_var.get() and not ts_was_installed:
                            self.install_teamspeak_only()
                            self.ts_path = self.find_teamspeak()
                            ts_was_installed = self.ts_path and self.ts_path.exists()
                        elif ts_was_installed:
                            self.log("✓ TeamSpeak 3 ist bereits installiert")
                        
                        if self.auto_install_saltychat_var.get():
                            if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                                self.install_saltychat_only()
                    
                    if getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get():
                        ts_was_installed = self.ts_path and self.ts_path.exists()
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            if hasattr(self, 'install_yaca_only'): self.install_yaca_only()
                        else:
                            self.log("⚠ YACA kann nicht installiert werden - TS3 nicht gefunden")
                
                self._apply_voice_plugin_choice()
            
            self.log("═" * 40)
            self.log("✓ SCHNELLSTART VORBEREITUNG ABGESCHLOSSEN")
            self.log("═" * 40)
            
            self.root.after(0, self._on_keep_cache_start)
            
        except Exception as e:
            self.log(f"FEHLER: {str(e)}")
            self.root.after(0, self._on_keep_cache_complete)
    
    def _on_keep_cache_start(self):
        """Startet das Spiel nach Cache-beibehalten Flow"""
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        
        if mode == 'fivem':
            fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
            if self.auto_connect_var.get():
                self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                self.log("Verbinde direkt mit CrimsonVeil (FiveM)...")
                self.join_crimsonveil()
            elif fivem_path:
                self.log("═══ FIVEM START ═══")
                self.log("Starte FiveM...")
                self._start_fivem()
            else:
                self.log("✗ FiveM nicht gefunden!")
        else:
            import time
            
            if self.auto_ts_var.get():
                if not self.is_teamspeak_running():
                    self.log("═══ TEAMSPEAK START ═══")
                    self.log("TeamSpeak wird gestartet...")
                    ts_started = self.start_teamspeak()
                    if not ts_started:
                        self.log("⚠ TeamSpeak konnte nicht gestartet werden!")
                else:
                    self.log("✓ TeamSpeak läuft bereits")
                
                if self.auto_ts_connect_var.get() and self.ts_started_by_launcher:
                    self.log("═══ TS VERBINDEN ═══")
                    self.show_voice_plugin_warning()
                    self.log("Verbinde TeamSpeak mit CrimsonVeil...")
                    time.sleep(3)
                    self.connect_teamspeak_to_crimsonveil()
                elif self.auto_ts_connect_var.get() and not self.ts_started_by_launcher:
                    self.log("ℹ️ TS-Verbindung übersprungen (TS läuft bereits)")
            
            if not self.is_steam_running():
                if self.auto_steam_var.get() or mode == 'redm':
                    self.log("═══ STEAM START ═══")
                    self.log("Steam wird gestartet (vor RedM)...")
                    steam_started = self.start_steam()
                    if not steam_started:
                        self.log("⚠ Steam konnte nicht gestartet werden!")
                        self.log("  Versuche RedM trotzdem zu starten...")
                else:
                    self.log("⚠ Steam läuft nicht - RedM könnte Probleme machen")
            else:
                self.log("✓ Steam läuft bereits")
            
            if self.redm_path:
                time.sleep(2)
                
                if self.auto_connect_var.get():
                    self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                    self.log("Verbinde direkt mit CrimsonVeil...")
                    self.join_crimsonveil()
                else:
                    self.log("═══ REDM START ═══")
                    self.log("Starte RedM...")
                    self._start_redm()
            else:
                self.log("✗ RedM nicht gefunden!")
        
        self.root.after(0, self._on_keep_cache_complete)
    
    def _on_keep_cache_complete(self):
        """Callback wenn Cache-beibehalten Start fertig"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="✓ GESTARTET", state=tk.NORMAL)
        
        self.root.after(3000, lambda: (
            self.keep_cache_btn.config(bg=COLORS['bg_panel'], text="⚡ STARTE MIT CACHE")
        ))
    
    def _on_keep_cache_complete(self):
        """Callback wenn Cache-beibehalten Start fertig"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="✓ GESTARTET", state=tk.NORMAL)
        
        self.root.after(3000, lambda: (
            self.keep_cache_btn.config(bg=COLORS['bg_panel'], text="⚡ STARTE MIT CACHE")
        ))
    
    def _trigger_connect(self):
        """Löst Verbindung zum aktuell gewählten Server aus via cmd"""
        try:
            import subprocess
            mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
            
            selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
            selected_server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
            if not selected_server:
                self.log("✗ Kein Server ausgewählt")
                return
            
            server = f"{selected_server['host']}:{selected_server.get('port', 30120)}"
            protocol = "fivem" if mode == 'fivem' else "redm"
            connect_url = f"{protocol}://connect/{server}"
            self.log(f"Trigger Connect: {connect_url}")
            subprocess.Popen(
                ['cmd', '/c', 'start', '', connect_url],
                shell=False,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            self.log(f"✓ Server-Connect ausgelöst: {selected_server['name']}")
            self.log("Fenster schließt in 5 Sekunden...")
            self.root.after(5000, self.root.quit)
        except Exception as e:
            self.log(f"✗ Connect fehlgeschlagen: {str(e)}")
            import traceback
            self.log(traceback.format_exc())
    
    def _set_last_server(self):
        """Setzt den aktuell gewählten Server als 'Letzter Server' in der Game-Config"""
        try:
            import configparser
            import os
            
            mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
            
            if mode == 'fivem':
                citizenfx_ini = Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "FiveM Application Data" / "CitizenFX.ini"
                if not citizenfx_ini.exists():
                    citizenfx_ini = Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "CitizenFX.ini"
            else:
                citizenfx_ini = Path(os.environ.get('LOCALAPPDATA', '')) / "RedM" / "RedM.app" / "CitizenFX.ini"
            
            if not citizenfx_ini.exists():
                self.log(f"✗ CitizenFX.ini nicht gefunden: {citizenfx_ini}")
                return
            
            selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
            selected_server = next((s for s in SERVER_CONFIG if self._get_server_display(s) == selected_label), SERVER_CONFIG[0] if SERVER_CONFIG else None)
            if not selected_server:
                self.log("✗ Kein Server ausgewählt")
                return
            
            server_ip = selected_server['host']
            server_port = selected_server.get('port', 30120)
            last_server = f"{server_ip}:{server_port}"
            
            self.log(f"Bearbeite: {citizenfx_ini}")
            self.log(f"Setze letzten Server: {selected_server['name']} ({last_server})")
            
            config = configparser.ConfigParser()
            config.optionxform = str
            config.read(citizenfx_ini)
            
            if not config.has_section('Game'):
                config.add_section('Game')
                self.log("  [Game] Sektion erstellt")
            
            config.set('Game', 'LastServer', last_server)
            config.set('Game', 'lastserver', last_server)
            config.set('Game', 'autoconnect', '1')
            
            with open(citizenfx_ini, 'w') as f:
                config.write(f)
            
            self.log(f"✓ Letzter Server gesetzt: {last_server}")
            self.log(f"  Config: {citizenfx_ini}")
            
        except Exception as e:
            self.log(f"✗ Config-Manipulation fehlgeschlagen: {str(e)}")
            import traceback
            self.log(traceback.format_exc())
    
    def _auto_connect_via_console(self):
        """Auto-Connect via F8 Konsole nach Wartezeit"""
        try:
            import subprocess
            self.log("Verbinde via Konsole...")
            # PowerShell Script: Aktiviere RedM Fenster, drücke F8, tippe connect
            ps_script = '''
Start-Sleep -Seconds 2
$wshell = New-Object -ComObject wscript.shell
$wshell.AppActivate("RedM")
Start-Sleep -Milliseconds 500
$wshell.SendKeys("{F8}")
Start-Sleep -Milliseconds 500
$wshell.SendKeys("connect 185.45.149.40:40120")
Start-Sleep -Milliseconds 200
$wshell.SendKeys("{ENTER}")
'''
            subprocess.Popen(['powershell', '-Command', ps_script], shell=False)
            self.log("✓ Connect-Befehl gesendet!")
            self.log("Fenster schließt in 5 Sekunden...")
            self.root.after(5000, self.root.quit)
        except Exception as e:
            self.log(f"✗ Auto-Connect fehlgeschlagen: {str(e)}")
    
    def _start_redm(self):
        """Startet RedM nach erfolgreicher Cache-Löschung (Steam muss vorher laufen!)"""
        self.log(f"DEBUG: _start_redm aufgerufen")
        
        # Prüfe ob Steam läuft (wichtig für RedM!)
        if not self.is_steam_running():
            self.log("⚠ WARNUNG: Steam scheint nicht zu laufen!")
            self.log("  RedM wird wahrscheinlich Fehler machen...")
        else:
            self.log("✓ Steam läuft - RedM Start möglich")
        
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        selected_server = self._get_server_by_label(selected_label)
        if not selected_label or not selected_server:
            selected_server = SERVER_CONFIG[0] if SERVER_CONFIG else None
        
        if self.redm_path and self.redm_path.exists():
            try:
                self.log(f"Starte RedM: {self.redm_path}")
                
                if selected_server and getattr(self, 'auto_connect_var', tk.BooleanVar(value=False)).get():
                    connect_target = selected_server['host']
                    if selected_server.get('port'):
                        connect_target = f"{selected_server['host']}:{selected_server['port']}"
                    
                    subprocess.Popen(
                        [str(self.redm_path), "+connect", connect_target],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ RedM gestartet + Auto-Connect zu {connect_target}")
                else:
                    subprocess.Popen(
                        [str(self.redm_path)],
                        shell=True,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log("✓ RedM gestartet!")
                
            except Exception as e:
                self.log(f"✗ Start fehlgeschlagen: {str(e)}")
                import traceback
                self.log(traceback.format_exc())
        else:
            self.log(f"✗ RedM Pfad nicht gefunden: {self.redm_path}")
    
    def _start_fivem(self):
        """Startet FiveM nach erfolgreicher Cache-Löschung"""
        self.log(f"DEBUG: _start_fivem aufgerufen")
        
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        selected_server = self._get_server_by_label(selected_label)
        if not selected_label or not selected_server:
            selected_server = SERVER_CONFIG[0] if SERVER_CONFIG else None
        
        fivem_path = getattr(self, 'fivem_path', None) or self.find_fivem()
        
        if fivem_path and fivem_path.exists():
            try:
                self.log(f"Starte FiveM: {fivem_path}")
                
                if selected_server and getattr(self, 'auto_connect_var', tk.BooleanVar(value=False)).get():
                    connect_target = selected_server['host']
                    if selected_server.get('port'):
                        connect_target = f"{selected_server['host']}:{selected_server['port']}"
                    
                    subprocess.Popen(
                        [str(fivem_path), "+connect", connect_target],
                        shell=False,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log(f"✓ FiveM gestartet + Auto-Connect zu {connect_target}")
                else:
                    subprocess.Popen(
                        [str(fivem_path)],
                        shell=True,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                    self.log("✓ FiveM gestartet!")
                    
            except Exception as e:
                self.log(f"✗ Start fehlgeschlagen: {str(e)}")
                import traceback
                self.log(traceback.format_exc())
        else:
            self.log("✗ FiveM Pfad nicht gefunden!")
    

    def change_custom_logo(self):
        from tkinter import filedialog
        import json
        from pathlib import Path
        file_path = filedialog.askopenfilename(title="Wähle dein Logo", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.ico")])
        if file_path:
            BRANDING['logo_path'] = file_path
            config_file = Path(__file__).parent / "zauberpoets_config.json"
            try:
                with open(config_file, 'r', encoding='utf-8') as f: cfg = json.load(f)
                cfg['branding']['logo_path'] = file_path
                with open(config_file, 'w', encoding='utf-8') as f: json.dump(cfg, f, indent=2, ensure_ascii=False)
                from PIL import Image, ImageTk
                img = Image.open(file_path).resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
                self.log("Logo erfolgreich geändert!")
            except: pass

    def add_custom_ts_server(self):
        from tkinter import simpledialog
        import json
        from pathlib import Path
        new_server = simpledialog.askstring("TS Server", "Gib die TS IP:Port ein:")
        if new_server:
            try:
                ip, port = new_server.split(':')
                new_entry = {'name': f"Custom TS: {ip}", 'host': ip, 'port': int(port)}
                ts_cfg_list = LAUNCHER_CONFIG.setdefault('teamspeak_servers', [])
                ts_cfg_list.append(new_entry)
                self.ts_combo['values'] = [s['name'] for s in ts_cfg_list]
                self.ts_combo.set(new_entry['name'])
                config_file = Path(__file__).parent / "zauberpoets_config.json"
                with open(config_file, 'r', encoding='utf-8') as f: cfg = json.load(f)
                cfg['teamspeak_servers'] = ts_cfg_list
                with open(config_file, 'w', encoding='utf-8') as f: json.dump(cfg, f, indent=2, ensure_ascii=False)
            except: pass

    def add_custom_server(self):
        from tkinter import simpledialog, messagebox
        import webbrowser, json
        from pathlib import Path

        answer = messagebox.askyesnocancel(
            "Server hinzufügen",
            "Ja = Serverliste im Browser öffnen\n"
            "Nein = Join-Code / IP:Port direkt eingeben\n"
            "Abbrechen = Schliessen"
        )
        if answer is True:
            webbrowser.open("https://servers.redm.net/")
            return
        elif answer is not False:
            return

        code = simpledialog.askstring(
            "Server hinzufügen",
            "Gib Cfx Join-Code (z.B. a1b2c3) ODER IP:Port ein:"
        )
        if not code:
            return

        ip = None
        port = 30120
        sv_name = "Custom Server"

        if ':' in code:
            parts = code.split(':')
            ip = parts[0].strip()
            port = int(parts[1].strip())
            sv_name = f"Custom: {ip}:{port}"
        else:
            join_code = code.strip()
            ip = f"cfx.re/join/{join_code}"
            port = 30120
            sv_name = f"Custom: {join_code}"

        if ip:
            new_entry = {'name': sv_name, 'host': ip, 'port': port, 'info_port': port, 'game_mode': 'redm'}
            SERVER_CONFIG.append(new_entry)
            self.server_combo['values'] = [self._get_server_display(s) for s in SERVER_CONFIG]
            self.server_combo.set(self._get_server_display(new_entry))
            config_file = Path(__file__).parent / "zauberpoets_config.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            cfg['servers'] = SERVER_CONFIG
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
            self.update_server_status()
    
    def install_yaca_only(self):
        import tempfile, zipfile, urllib.request
        from pathlib import Path
        self.log("═══ YACA PLUGIN AUTO-INSTALLATION ═══")
        if not self.ts_path or not self.ts_path.exists():
            self.log("✗ TeamSpeak 3 nicht gefunden! YACA kann nicht installiert werden.")
            return False
        try:
            ts_folder = self.ts_path.parent
            plugins_folder = ts_folder / "plugins"
            plugins_folder.mkdir(parents=True, exist_ok=True)
            
            api_url = "https://api.github.com/repos/yaca-systems/yaca-voice/releases/latest"
            req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
            d_url = None
            try:
                with urllib.request.urlopen(req, timeout=10) as r:
                    data = __import__('json').loads(r.read().decode())
                    for a in data.get('assets', []):
                        name = a['name'].lower()
                        if 'plugin' in name and (name.endswith('.zip') or name.endswith('.ts3_plugin')):
                            d_url = a['browser_download_url']
                            break
            except Exception as e:
                self.log(f"✗ YACA API Fehler: {e}")
                self.log("   Bitte prüfe YACA manuell auf:")
                self.log("   https://yaca.systems")
                return False
                
            if not d_url:
                self.log("✗ YACA Download URL nicht gefunden")
                self.log("   Bitte prüfe YACA manuell auf:")
                self.log("   https://yaca.systems")
                return False
                
            y_file = Path(tempfile.gettempdir()) / "yaca_plugin.zip"
            import subprocess
            subprocess.run(
                ["powershell", "-Command", f"Invoke-WebRequest -Uri '{d_url}' -OutFile '{y_file}'"],
                check=True,
                capture_output=True
            )
            if not y_file.exists() or y_file.stat().st_size < 1000:
                self.log("✗ YACA Download fehlgeschlagen")
                return False
            with zipfile.ZipFile(y_file, 'r') as z:
                try:
                    z.extractall(plugins_folder)
                except Exception as e:
                    self.log(f"✗ YACA Entpacken fehlgeschlagen: {e}")
                    return False
            try: y_file.unlink()
            except: pass
            self.log("  Bitte starte TeamSpeak neu.")
            return True
        except Exception as e:
            self.log(f"✗ YACA Fehler: {e}")
            return False
    
    def _get_plugin_for_current_server(self):
        """Gibt das zugewiesene Plugin für den aktuell gewählten Server zurück"""
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_label:
            return None
        selected_server = self._get_server_by_label(selected_label)
        if not selected_server:
            return None
        return VOICE_PLUGIN_MAP.get(selected_server['name'])
    
    def refresh_voice_plugin_map(self):
        """Aktualisiert die Liste der Voice-Plugin-Zuordnungen"""
        if not hasattr(self, 'voice_map_listbox'):
            return
        self.voice_map_listbox.delete(0, tk.END)
        for server, plugin in VOICE_PLUGIN_MAP.items():
            self.voice_map_listbox.insert(tk.END, f"{server} → {plugin}")
    
    def add_voice_plugin_mapping(self):
        """Fügt eine neue Voice-Plugin-Zuordnung hinzu"""
        server_name, plugin = self._open_server_plugin_mapping_dialog()
        if not server_name or not plugin:
            return
        VOICE_PLUGIN_MAP[server_name] = plugin
        self.save_voice_plugin_map()
        self.refresh_voice_plugin_map()
        self.log(f"✓ Mapping gesetzt: {server_name} → {plugin}")
    
    def remove_voice_plugin_mapping(self):
        """Entfernt die ausgewählte Voice-Plugin-Zuordnung"""
        selection = getattr(self, 'voice_map_listbox', None)
        if not selection:
            return
        index = selection.curselection()
        if not index:
            return
        
        keys = list(VOICE_PLUGIN_MAP.keys())
        if index[0] < len(keys):
            server = keys[index[0]]
            del VOICE_PLUGIN_MAP[server]
            self.save_voice_plugin_map()
            self.refresh_voice_plugin_map()
            self.log(f"✓ Mapping entfernt: {server}")
    
    def edit_voice_plugin_mapping(self, event=None):
        """Bearbeitet die ausgewählte Zuordnung"""
        selection = getattr(self, 'voice_map_listbox', None)
        if not selection:
            return
        index = selection.curselection()
        if not index:
            return
        
        keys = list(VOICE_PLUGIN_MAP.keys())
        if index[0] >= len(keys):
            return
        
        server = keys[index[0]]
        current_plugin = VOICE_PLUGIN_MAP.get(server, 'none')
        
        new_server, new_plugin = self._open_server_plugin_mapping_dialog(preselected_server=server, preselected_plugin=current_plugin)
        if not new_server or not new_plugin:
            return
        
        if new_server != server:
            del VOICE_PLUGIN_MAP[server]
        VOICE_PLUGIN_MAP[new_server] = new_plugin
        self.save_voice_plugin_map()
        self.refresh_voice_plugin_map()
        self.log(f"✓ Mapping aktualisiert: {new_server} → {new_plugin}")
    
    def save_voice_plugin_map(self):
        """Speichert die Voice-Plugin-Zuordnung in die Config"""
        try:
            config_file = Path(__file__).parent / "zauberpoets_config.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            cfg['voice_plugin_map'] = {k: v for k, v in VOICE_PLUGIN_MAP.items() if v}
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.log(f"✗ Fehler beim Speichern des Mappings: {e}")
    
    def _get_plugin_for_current_server(self):
        """Gibt das zugewiesene Plugin für den aktuell gewählten Server zurück"""
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_label:
            return None
        selected_server = self._get_server_by_label(selected_label)
        if not selected_server:
            return None
        return VOICE_PLUGIN_MAP.get(selected_server['name'])
    
    def refresh_voice_plugin_map(self):
        """Aktualisiert die Liste der Voice-Plugin-Zuordnungen"""
        if not hasattr(self, 'voice_map_listbox'):
            return
        self.voice_map_listbox.delete(0, tk.END)
        for server, plugin in VOICE_PLUGIN_MAP.items():
            self.voice_map_listbox.insert(tk.END, f"{server} → {plugin}")
    
    def add_voice_plugin_mapping(self):
        """Fügt eine neue Voice-Plugin-Zuordnung hinzu"""
        server_name, plugin = self._open_server_plugin_mapping_dialog()
        if not server_name or not plugin:
            return
        VOICE_PLUGIN_MAP[server_name] = plugin
        self.save_voice_plugin_map()
        self.refresh_voice_plugin_map()
        self.log(f"✓ Mapping gesetzt: {server_name} → {plugin}")
    
    def remove_voice_plugin_mapping(self):
        """Entfernt die ausgewählte Voice-Plugin-Zuordnung"""
        selection = getattr(self, 'voice_map_listbox', None)
        if not selection:
            return
        index = selection.curselection()
        if not index:
            return
        
        keys = list(VOICE_PLUGIN_MAP.keys())
        if index[0] < len(keys):
            server = keys[index[0]]
            del VOICE_PLUGIN_MAP[server]
            self.save_voice_plugin_map()
            self.refresh_voice_plugin_map()
            self.log(f"✓ Mapping entfernt: {server}")
    
    def edit_voice_plugin_mapping(self, event=None):
        """Bearbeitet die ausgewählte Zuordnung"""
        selection = getattr(self, 'voice_map_listbox', None)
        if not selection:
            return
        index = selection.curselection()
        if not index:
            return
        
        keys = list(VOICE_PLUGIN_MAP.keys())
        if index[0] >= len(keys):
            return
        
        server = keys[index[0]]
        current_plugin = VOICE_PLUGIN_MAP.get(server, 'none')
        
        new_server, new_plugin = self._open_server_plugin_mapping_dialog(preselected_server=server, preselected_plugin=current_plugin)
        if not new_server or not new_plugin:
            return
        
        if new_server != server:
            del VOICE_PLUGIN_MAP[server]
        VOICE_PLUGIN_MAP[new_server] = new_plugin
        self.save_voice_plugin_map()
        self.refresh_voice_plugin_map()
        self.log(f"✓ Mapping aktualisiert: {new_server} → {new_plugin}")
    
    def save_voice_plugin_map(self):
        """Speichert die Voice-Plugin-Zuordnung in die Config"""
        try:
            config_file = Path(__file__).parent / "zauberpoets_config.json"
            with open(config_file, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            cfg['voice_plugin_map'] = {k: v for k, v in VOICE_PLUGIN_MAP.items() if v}
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.log(f"✗ Fehler beim Speichern des Mappings: {e}")
    
    def _apply_voice_plugin_choice(self):
        """Aktiviert das gewählte Voice-Plugin basierend auf Radio-Button-Auswahl oder Server-Mapping"""
        choice = getattr(self, 'active_voice_plugin', tk.StringVar(value="none")).get()
        mode = getattr(self, 'game_mode_var', tk.StringVar(value="redm")).get()
        
        # Prüfe ob es eine Server-spezifische Zuordnung gibt
        server_mapped_plugin = self._get_plugin_for_current_server()
        if server_mapped_plugin:
            choice = server_mapped_plugin
            self.log(f"🔗 Server-Mapping aktiv: Plugin '{choice}' für aktuellen Server")
        
        if choice == "none":
            self.log(f"{'TS' if mode == 'redm' else 'FiveM'} Voice Plugin: Keins aktiviert")
            return
        
        if mode == 'fivem':
            self._apply_fivem_voice_plugin(choice)
            return
        
        # RedM: TS Plugin Ordner
        if not self.ts_path or not self.ts_path.exists():
            self.log("⚠ TS3 nicht gefunden - Plugin-Aktivierung übersprungen")
            return
        plugins_folder = self.ts_path.parent / "plugins"
        if not plugins_folder.exists():
            self.log("⚠ Plugins-Ordner nicht gefunden")
            return
        def sps(n, e):
            for f in plugins_folder.glob(f"*{n}*"):
                if f.is_file():
                    p = str(f)
                    d = p.endswith(".disabled")
                    try:
                        if e and d: f.rename(p[:-9])
                        elif not e and not d: f.rename(p + ".disabled")
                    except: pass
        if choice == "yaca":
            sps("yaca", True); sps("saltychat", False)
            self.log("✓ YACA aktiviert, SaltyChat deaktiviert")
        elif choice == "saltychat":
            sps("saltychat", True); sps("yaca", False)
            self.log("✓ SaltyChat aktiviert, YACA deaktiviert")
    
    def _apply_fivem_voice_plugin(self, choice):
        """Aktiviert das Voice-Plugin für FiveM"""
        from pathlib import Path
        import os
        
        if choice == "mumble":
            mumble_paths = [
                Path(os.environ.get('LOCALAPPDATA', '')) / "Mumble" / "mumble.exe",
                Path("C:/") / "Program Files" / "Mumble" / "mumble.exe",
                Path("C:/") / "Program Files (x86)" / "Mumble" / "mumble.exe",
            ]
            mumble_found = any(p.exists() for p in mumble_paths)
            if mumble_found:
                self.log("✓ Mumble bereit für FiveM (manuell im Spiel aktivieren)")
            else:
                self.log("⚠ Mumble nicht gefunden - bitte Mumble installieren")
            return
        
        if choice == "saltychat_fivem":
            fivem_plugin_paths = [
                Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "FiveM Application Data" / "plugins",
                Path(os.environ.get('LOCALAPPDATA', '')) / "FiveM" / "plugins",
            ]
            found = False
            for plugins_folder in fivem_plugin_paths:
                if plugins_folder.exists():
                    def sps(n, e):
                        for f in plugins_folder.glob(f"*{n}*"):
                            if f.is_file():
                                p = str(f)
                                d = p.endswith(".disabled")
                                try:
                                    if e and d: f.rename(p[:-9])
                                    elif not e and not d: f.rename(p + ".disabled")
                                except: pass
                    sps("saltychat", True)
                    sps("mumble", False)
                    self.log("✓ SaltyChat (FiveM) aktiviert")
                    found = True
                    break
            if not found:
                self.log("⚠ FiveM Plugins-Ordner nicht gefunden - SaltyChat manuell aktivieren")
            return
    def _get_plugin_for_current_server(self):
        """Gibt das zugewiesene Plugin für den aktuell gewählten Server zurück"""
        selected_label = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_label:
            return None
        selected_server = self._get_server_by_label(selected_label)
        if not selected_server:
            return None
        return VOICE_PLUGIN_MAP.get(selected_server['name'])
    
    def _switch_voice_plugin(self):
        self._apply_voice_plugin_choice()
    
def main():
    root = tk.Tk()
    
    try:
        root.iconbitmap('crimson_icon.ico')
    except:
        pass
    
    app = CacheClearerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
