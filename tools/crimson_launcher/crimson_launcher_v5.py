#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  CRIMSONVEIL LAUNCHER v6.4                                                   ║
║  Der Wilde Westen RP - RedM Client Cache Cleaner                             ║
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
from urllib.parse import urlparse
from PIL import Image, ImageTk

# ═══════════════════════════════════════════════════════════════════════════════
# KONFIGURATION - TS USERNAME SPEICHERN
# ═══════════════════════════════════════════════════════════════════════════════

CONFIG_FILE = Path.home() / ".crimsonveil" / "launcher_config.json"

def load_config():
    """Lädt die Launcher Konfiguration"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(config):
    """Speichert die Launcher Konfiguration"""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

# ═══════════════════════════════════════════════════════════════════════════════
# CRIMSONVEIL DESIGN SYSTEM - CI GETREU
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
# CACHE CONFIGURATION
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
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind('<Enter>', self.show)
        self.widget.bind('<Leave>', self.hide)
    
    def show(self, event=None):
        x, y, _, _ = self.widget.bbox('insert')
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(
            self.tooltip,
            text=self.text,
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
    APP_NAME = "CrimsonVeilLauncher"
    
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
        self.configure(bg='#000000')
        
        # Größe und Position (unten mittig)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        width = 450
        height = 80
        x = (screen_width - width) // 2
        y = screen_height - height - 100
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Border
        self.frame = tk.Frame(self, bg='#000000', bd=2, relief=tk.SOLID, highlightbackground='#4a0000', highlightthickness=1)
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas für Scanner
        self.canvas = tk.Canvas(self.frame, bg='#000000', height=30, highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=20, pady=(15, 0))
        
        # Scanner Balken (12 Blöcke)
        self.blocks = []
        for i in range(12):
            x1 = 25 + (i * 32)
            b = self.canvas.create_rectangle(x1, 10, x1+22, 22, fill='#200000', outline='')
            self.blocks.append(b)
            
        # Zitate Label
        self.quotes = [
            "Analysiere Gesetzlose...",
            "Säubere Spuren im Sand...",
            "Lade Revolver...",
            "Striegle Pferde...",
            "Überprüfe Steckbriefe...",
            "Mische Karten im Saloon...",
            "Warte auf den High Noon...",
            "Sichere CrimsonVeil...",
            "Kontaktiere den Sheriff...",
            "Destilliere Schwarzgebrannten...",
            "Poliere die Sporen..."
        ]
        self.quote_label = tk.Label(
            self.frame,
            text=self.quotes[0],
            bg='#000000',
            fg=COLORS['text_secondary'],
            font=('Arial', 10, 'italic')
        )
        self.quote_label.pack(pady=(5, 10))
        
        self.active = True
        self.step = 0
        self.direction = 1
        
        self.animate()
        self.rotate_quotes()
        
    def animate(self):
        if not self.active: return
        
        # Alle abdunkeln
        for b in self.blocks:
            self.canvas.itemconfig(b, fill='#200000')
            
        # Fokus setzen
        idx = self.step
        self.canvas.itemconfig(self.blocks[idx], fill='#ff0000')
        
        # Schweifeffekt
        if idx - self.direction >= 0 and idx - self.direction < 12:
            self.canvas.itemconfig(self.blocks[idx - self.direction], fill='#8b0000')
        if idx - 2*self.direction >= 0 and idx - 2*self.direction < 12:
            self.canvas.itemconfig(self.blocks[idx - 2*self.direction], fill='#4a0000')
            
        self.step += self.direction
        if self.step >= 11 or self.step <= 0:
            self.direction *= -1
            
        self.after(80, self.animate)
        
    def rotate_quotes(self):
        if not self.active: return
        import random
        self.quote_label.config(text=random.choice(self.quotes))
        self.after(3000, self.rotate_quotes)
        
    def close(self):
        self.active = False
        self.destroy()

class CacheClearerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CRIMSONVEIL LAUNCHER v6.4")
        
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
        
        # Window ist jetzt komplett normal - kein Custom Drag nötig
        
        # Status
        self.cache_sizes = {}
        self.total_size = 0
        self.redm_path = None
        self.cache_vars = {}  # Für selektive Checkboxes
        self.autostart_enabled_var = tk.BooleanVar(value=AutostartManager.is_in_autostart())
        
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
        
        # Symmetrische Ränder & Features aus v6.1
        self.border_top = 5
        self.border_side = 2
        self.border_bottom = 2
        self.launcher_concealed = True # Startet standardmäßig verschleiert
        self.kitt_overlay = None

        # Resize Grip hinzufügen
        self.add_resize_grip()
        
        # Build UI
        self.build_ui()
        
        # Windows Resize funktioniert automatisch
        
        # Bind window resize for responsive scaling
        self.root.bind('<Configure>', self.on_window_resize)
        
        # Initialer Conceal Setup
        self.root.after(100, self.initial_conceal_setup)
        self.root.bind('<Configure>', self.on_window_resize)
        
        # Initial scan
        self.scan_cache()
    
    def set_ci_icon(self):
        """Setze echtes CI Icon für Fenster und Taskleiste"""
        try:
            # Versuche Mond-Icon zu laden
            icon_path = "crimson_moon.ico"
            if not os.path.exists(icon_path):
                icon_path = "crimson_icon.ico"
            
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                print(f"Echtes Icon geladen: {icon_path}")
            else:
                # Fallback: erstelle programmatisches Icon
                icon_size = (32, 32)
                img = Image.new('RGBA', icon_size, color=(0, 0, 0, 0))
                
                from PIL import ImageDraw
                draw = ImageDraw.Draw(img)
                
                # CI Crimson Design
                draw.rectangle([0, 0, 31, 31], fill=(20, 20, 20, 255))
                draw.rectangle([0, 0, 31, 31], outline=(139, 0, 0, 255), width=2)
                
                # CI Text
                try:
                    draw.text((16, 16), "CI", fill=(139, 0, 0, 255), anchor="mm", font=None)
                except:
                    draw.line([(8, 10), (8, 22)], fill=(139, 0, 0, 255), width=2)
                    draw.line([(12, 10), (12, 22)], fill=(139, 0, 0, 255), width=2)
                    draw.line([(10, 10), (14, 10)], fill=(139, 0, 0, 255), width=2)
                    draw.line([(10, 22), (14, 22)], fill=(139, 0, 0, 255), width=2)
                
                self.icon_photo = ImageTk.PhotoImage(img)
                self.root.iconphoto(True, self.icon_photo)
                
        except Exception as e:
            print(f"Icon Fehler: {e}")
            # Fallback auf Standard-Icon
    
    def create_custom_title_bar(self):
        """Erstellt schöne CI-Title Bar statt hässlichem Windows-Rahmen"""
        # Title Bar Frame
        self.title_bar = tk.Frame(self.root, bg=COLORS['crimson'], height=30)
        self.title_bar.pack(fill=tk.X, side=tk.TOP)
        self.title_bar.pack_propagate(False)
        
        # Icon und Titel
        title_left = tk.Frame(self.title_bar, bg=COLORS['crimson'])
        title_left.pack(side=tk.LEFT, fill=tk.Y)
        
        # Kleines Mond-Icon
        try:
            icon_path = "temp_icon/crinsmon_Logo_transparent.png"
            if os.path.exists(icon_path):
                icon_img = Image.open(icon_path)
                icon_img = icon_img.resize((20, 20), Image.Resampling.LANCZOS)
                self.title_icon = ImageTk.PhotoImage(icon_img)
                icon_label = tk.Label(title_left, image=self.title_icon, bg=COLORS['crimson'])
                icon_label.pack(side=tk.LEFT, padx=(8, 5), pady=5)
        except:
            pass
        
        # Kein Text - nur Icon
        
        # Window Controls (rechts)
        controls = tk.Frame(self.title_bar, bg=COLORS['crimson'])
        controls.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Minimize Button
        self.btn_minimize = tk.Label(
            controls, text="−", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 12, 'bold'), width=3
        )
        self.btn_minimize.pack(side=tk.LEFT, padx=2, pady=2)
        self.btn_minimize.bind('<Button-1>', lambda e: self.minimize_window())
        self.btn_minimize.bind('<Enter>', lambda e: self.btn_minimize.config(bg=COLORS['accent']))
        self.btn_minimize.bind('<Leave>', lambda e: self.btn_minimize.config(bg=COLORS['crimson']))
        
        # Maximize/Restore Button
        self.btn_maximize = tk.Label(
            controls, text="□", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 10, 'bold'), width=3
        )
        self.btn_maximize.pack(side=tk.LEFT, padx=2, pady=2)
        self.btn_maximize.bind('<Button-1>', lambda e: self.toggle_maximize())
        self.btn_maximize.bind('<Enter>', lambda e: self.btn_maximize.config(bg=COLORS['accent']))
        self.btn_maximize.bind('<Leave>', lambda e: self.btn_maximize.config(bg=COLORS['crimson']))
        
        # Close Button (rot)
        self.btn_close = tk.Label(
            controls, text="×", bg=COLORS['crimson'], fg=COLORS['text_light'],
            font=('Arial', 12, 'bold'), width=3
        )
        self.btn_close.pack(side=tk.LEFT, padx=(2, 8), pady=2)
        self.btn_close.bind('<Button-1>', lambda e: self.close_window())
        self.btn_close.bind('<Enter>', lambda e: self.btn_close.config(bg='#8B0000'))
        self.btn_close.bind('<Leave>', lambda e: self.btn_close.config(bg=COLORS['crimson']))
        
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
        # Basis: 1920x1080 = 650x900
        base_width = 1920
        base_height = 1080
        base_win_width = 650
        base_win_height = 900
        
        # Skalierungsfaktor berechnen (min 0.7, max 1.3)
        width_scale = screen_width / base_width
        height_scale = screen_height / base_height
        scale = min(width_scale, height_scale)
        scale = max(0.7, min(1.3, scale))
        
        # Fenstergröße berechnen
        self.window_width = int(base_win_width * scale)
        self.window_height = int(base_win_height * scale)
        
        # Min/Max Grenzen (auch skaliert)
        self.min_width = int(500 * scale)
        self.min_height = int(600 * scale)
        self.max_width = int(1200 * scale)
        self.max_height = int(1600 * scale)
        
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
    
    def initial_conceal_setup(self):
        """Initiales Einklappen beim Programmstart"""
        self.toggle_all_panels(expand=False)
        if hasattr(self, 'hide_all_btn'):
            self.hide_all_btn.config(
                text="✧ Launcher entschleiern!", 
                bg='#2e7d32' # Kräftiges Grün
            )
        # Tooltip Text Update - falls vorhanden
        self.adjust_window_height()

    def toggle_panel(self, panel_name):
        content_frame = getattr(self, f"{panel_name}_content")
        header_label = getattr(self, f"{panel_name}_header_label")
        
        if content_frame.winfo_viewable():
            content_frame.pack_forget()
            header_label.config(text=header_label.cget("text").replace("▼", "▶"))
        else:
            content_frame.pack(fill=tk.X)
            header_label.config(text=header_label.cget("text").replace("▶", "▼"))
            
        self.adjust_window_height()

    def toggle_all_panels(self, expand=True):
        panels = ['cache', 'options', 'server', 'log', 'ts']
        for p in panels:
            if hasattr(self, f"{p}_content"):
                content_frame = getattr(self, f"{p}_content")
                header_label = getattr(self, f"{p}_header_label")
                if expand:
                    content_frame.pack(fill=tk.X)
                    header_label.config(text=header_label.cget("text").replace("▶", "▼"))
                else:
                    content_frame.pack_forget()
                    header_label.config(text=header_label.cget("text").replace("▼", "▶"))
        self.adjust_window_height()

    def toggle_conceal(self):
        """Toggle zwischen Verschleiern und Entschleiern"""
        self.launcher_concealed = not self.launcher_concealed
        
        if self.launcher_concealed:
            self.toggle_all_panels(expand=False)
            self.hide_all_btn.config(
                text="✧ Launcher entschleiern!", 
                bg='#2e7d32'
            )
        else:
            self.toggle_all_panels(expand=True)
            self.hide_all_btn.config(
                text="❖ Launcher verschleiern!", 
                bg=COLORS['crimson']
            )
        
        self.adjust_window_height()

    def adjust_window_height(self):
        """Passt die Fensterhöhe an den Inhalt an (Snap-to-Content)"""
        self.root.update_idletasks()
        
        if hasattr(self, 'scrollable_frame'):
            needed_height = self.scrollable_frame.winfo_reqheight()
            # Titlebar (30px) + Ränder + Header
            header_height = 250 # Schätzung für den Logo-Bereich
            total_height = needed_height + 30 + header_height
            
            # Maximale Höhe begrenzen
            screen_height = self.root.winfo_screenheight()
            max_h = min(total_height, screen_height - 100)
            
            curr_x = self.root.winfo_x()
            curr_y = self.root.winfo_y()
            self.root.geometry(f"{self.root.winfo_width()}x{int(max_h)}+{curr_x}+{curr_y}")

    def build_ui(self):
        """Erstellt die moderne Benutzeroberfläche"""
        # ═══════════════════════════════════════════════════════════════════════
        # MAIN CONTAINER WITH 5PX TOP BORDER
        # ═══════════════════════════════════════════════════════════════════════
        main_container = tk.Frame(self.root, bg=COLORS['crimson'], bd=0)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 5 Pixel Top Rahmen (User Request v6.4)
        self.top_accent = tk.Frame(main_container, bg=COLORS['crimson_bright'], height=5)
        self.top_accent.pack(fill=tk.X)
        
        inner_container = tk.Frame(main_container, bg=COLORS['bg_dark'])
        inner_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=(0, 2))
        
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
        
        # CrimsonVeil Logo - Mond Symbol wie im Screenshot
        logo_text = tk.Label(
            header,
            text="☽",
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 48)
        )
        logo_text.pack(pady=(5, 0))
        
        # Decorative top line - länger wie im Screenshot
        top_line = tk.Frame(header, bg=COLORS['crimson'], height=2, width=200)
        top_line.pack(pady=(10, 5))
        
        # Main title - wie im Screenshot
        self.title_label = tk.Label(
            header,
            text="CRIMSONVEIL",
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
            text="1895. Nicht jeder ist für dieses Land bestimmt. Der Schleier wirkt - auch wenn du ihn nicht siehst.",
            bg=COLORS['bg_dark'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        desc.pack(pady=(10, 0))
        
        # Conceal Button (v6.1 Feature)
        self.hide_all_btn = tk.Button(
            header,
            text="❖ Launcher verschleiern!",
            bg=COLORS['crimson'],
            fg='#ffffff',
            font=('Arial', 11, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor='hand2',
            command=self.toggle_conceal
        )
        self.hide_all_btn.pack(pady=(20, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # TEAMSPEAK USERNAME PANEL
        # ═══════════════════════════════════════════════════════════════════════
        ts_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        ts_panel.pack(fill=tk.X, pady=(0, 15))
        
        ts_header = tk.Frame(ts_panel, bg=COLORS['accent'], cursor='hand2')
        ts_header.pack(fill=tk.X)
        ts_header.bind("<Button-1>", lambda e: self.toggle_panel('ts'))
        
        self.ts_header_label = tk.Label(
            ts_header,
            text="▼ TS Username",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        )
        self.ts_header_label.pack(anchor=tk.W, padx=15, pady=5)
        self.ts_header_label.bind("<Button-1>", lambda e: self.toggle_panel('ts'))
        
        self.ts_content = tk.Frame(ts_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        self.ts_content.pack(fill=tk.X)
        
        # Horizontal: Label + Entry + Button
        ts_row = tk.Frame(self.ts_content, bg=COLORS['bg_panel'])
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
        cache_header = tk.Frame(status_panel, bg=COLORS['accent'], cursor='hand2')
        cache_header.pack(fill=tk.X)
        cache_header.bind("<Button-1>", lambda e: self.toggle_panel('cache'))
        
        self.cache_header_label = tk.Label(
            cache_header,
            text="▼ CACHE STATUS",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        )
        self.cache_header_label.pack(anchor=tk.W, padx=15, pady=5)
        self.cache_header_label.bind("<Button-1>", lambda e: self.toggle_panel('cache'))
        
        # Panel content
        self.cache_content = tk.Frame(status_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        self.cache_content.pack(fill=tk.X)
        
        # Cache folders mit Checkboxen
        self.cache_labels = {}
        self.cache_checkboxes = {}
        for folder_info in CACHE_FOLDERS:
            folder_id = folder_info['id']
            folder_name = folder_info['name']
            folder_desc = folder_info['desc']
            
            row = tk.Frame(self.cache_content, bg=COLORS['bg_panel'])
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
        sep = tk.Frame(self.cache_content, bg=COLORS['border_subtle'], height=1)
        sep.pack(fill=tk.X, pady=8)
        
        # Total
        total_row = tk.Frame(self.cache_content, bg=COLORS['bg_panel'])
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
        
        # ═══════════════════════════════════════════════════════════════════════
        # OPTIONS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        options_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        options_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Panel header
        options_header = tk.Frame(options_panel, bg=COLORS['accent'], cursor='hand2')
        options_header.pack(fill=tk.X)
        options_header.bind("<Button-1>", lambda e: self.toggle_panel('options'))
        
        self.options_header_label = tk.Label(
            options_header,
            text="▼ OPTIONEN",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        )
        self.options_header_label.pack(anchor=tk.W, padx=15, pady=8)
        self.options_header_label.bind("<Button-1>", lambda e: self.toggle_panel('options'))
        
        # Options content
        self.options_content = tk.Frame(options_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        self.options_content.pack(fill=tk.X)
        
        self.auto_start_var = tk.BooleanVar(value=False)
        self.auto_steam_var = tk.BooleanVar(value=False)
        self.auto_connect_var = tk.BooleanVar(value=False)
        self.auto_ts_var = tk.BooleanVar(value=False)
        self.auto_ts_connect_var = tk.BooleanVar(value=False)
        self.auto_install_redm_var = tk.BooleanVar(value=False)
        self.auto_install_ts_var = tk.BooleanVar(value=False)
        self.auto_install_saltychat_var = tk.BooleanVar(value=False)
        
        # Checkbox Frame
        checkbox_frame = tk.Frame(self.options_content, bg=COLORS['bg_panel'])
        checkbox_frame.pack(fill=tk.X)
        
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
            text="☐ Direkt zu CrimsonVeil verbinden",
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
        status_frame = tk.Frame(self.options_content, bg=COLORS['bg_panel'])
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
        
        # RedM Status
        self.redm_path = self.find_redm()
        redm_status = "✓ Gefunden" if self.redm_path else "✗ Nicht gefunden"
        redm_color = COLORS['success_bright'] if self.redm_path else COLORS['error']
        
        tk.Label(
            status_frame,
            text=f"RedM: {redm_status}",
            bg=COLORS['bg_panel'],
            fg=redm_color,
            font=('Arial', 9)
        ).pack(anchor=tk.W)
        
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
        
        # Install Status Labels
        install_frame = tk.Frame(self.options_content, bg=COLORS['bg_panel'])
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
        
        # SaltyChat Auto-Install (separat, auch wenn TS3 schon installiert ist)
        self.checkbox_install_saltychat_label = tk.Label(
            install_frame,
            text="☐ SaltyChat Plugin installieren",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            cursor='hand2'
        )
        self.checkbox_install_saltychat_label.pack(anchor=tk.W, pady=(5, 0))
        self.checkbox_install_saltychat_label.bind('<Button-1>', self.toggle_install_saltychat_checkbox)
        self.checkbox_install_saltychat_label.bind('<Enter>', lambda e: self.checkbox_install_saltychat_label.config(fg=COLORS['text_primary']))
        self.checkbox_install_saltychat_label.bind('<Leave>', lambda e: self.checkbox_install_saltychat_label.config(fg=COLORS['text_secondary'] if not self.auto_install_saltychat_var.get() else COLORS['success']))
        
        # ═══════════════════════════════════════════════════════════════════════
        # SERVER STATUS PANEL - CRIMSONVEIL
        # ═══════════════════════════════════════════════════════════════════════
        server_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        server_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Panel header
        server_header = tk.Frame(server_panel, bg=COLORS['accent'])
        server_header.pack(fill=tk.X)
        
        tk.Label(
            server_header,
            text="🌐 CRIMSONVEIL SERVER",
            bg=COLORS['accent'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 10, 'bold')
        ).pack(anchor=tk.W, padx=15, pady=8)
        
        # Panel content
        self.server_content = tk.Frame(server_panel, bg=COLORS['bg_panel'], padx=15, pady=10)
        self.server_content.pack(fill=tk.X)
        
        # Server Status Label (wird dynamisch aktualisiert)
        self.server_status_label = tk.Label(
            self.server_content,
            text="Server-Status wird geprüft...",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        )
        self.server_status_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Spieleranzahl
        self.server_players_label = tk.Label(
            self.server_content,
            text="",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        self.server_players_label.pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════════════
        # START BUTTONS - DIREKT UNTER SERVER STATUS
        # ═══════════════════════════════════════════════════════════════════════
        start_section = tk.Frame(content, bg=COLORS['bg_dark'])
        start_section.pack(fill=tk.X, pady=(0, 15))
        
        # Button Frame für nebeneinander
        btn_frame = tk.Frame(start_section, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        # Button 1: STARTE RP! (rot)
        self.start_btn = tk.Button(
            btn_frame,
            text="🎮 STARTE RP!",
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
        
        # Button 2: MIT CACHE (schwarz/dunkel)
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
        
        # Hover-Effekt für STARTE RP Button
        def on_start_hover(event):
            self.start_btn.config(
                bg=COLORS['crimson_bright'],
                fg='#FFD700',
                relief=tk.SUNKEN
            )
        
        def on_start_leave(event):
            self.start_btn.config(
                bg=COLORS['crimson'],
                fg=COLORS['text_primary'],
                relief=tk.RAISED
            )
        
        self.start_btn.bind('<Enter>', on_start_hover)
        self.start_btn.bind('<Leave>', on_start_leave)
        
        # Hover-Effekt für CACHE BEHALTEN Button
        def on_keep_hover(event):
            self.keep_cache_btn.config(
                bg=COLORS['accent'],
                fg=COLORS['crimson_bright'],
                relief=tk.SUNKEN
            )
        
        def on_keep_leave(event):
            self.keep_cache_btn.config(
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                relief=tk.RAISED
            )
        
        self.keep_cache_btn.bind('<Enter>', on_keep_hover)
        self.keep_cache_btn.bind('<Leave>', on_keep_leave)
        
        # Tooltips für Buttons
        ToolTip(self.start_btn, "Löscht Cache und startet RedM + TeamSpeak")
        ToolTip(self.keep_cache_btn, "Startet RedM ohne Cache zu löschen")
        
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
        
        # Log content
        self.log_content = tk.Frame(log_panel, bg=COLORS['bg_dark'])
        self.log_content.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        scrollbar = tk.Scrollbar(self.log_content, bg=COLORS['bg_dark'], troughcolor=COLORS['bg_panel'])
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(
            self.log_content,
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
        self.log("CrimsonVeil Launcher v6.4 gestartet")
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
        
        # RedM automatisch suchen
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
        
        # Tips anzeigen
        if self.redm_path and not self.auto_start_var.get():
            self.log("Tip: Aktiviere 'RedM automatisch starten' für Komfort")
        if self.steam_path and not steam_running and not self.auto_steam_var.get():
            self.log("Tip: Aktiviere 'Steam automatisch starten' damit RedM keine Probleme macht")
    
    def update_server_status(self):
        """Aktualisiert den Server Status im UI"""
        import threading
        
        def check_status():
            status = self.get_server_status()
            
            if status['online']:
                status_text = f"🟢 ONLINE (Port {status['port']})"
                status_color = COLORS['success_bright']
                players_text = f"👥 {status['players']} / {status['max_players']} Spieler online"
            else:
                status_text = "🔴 OFFLINE"
                status_color = COLORS['error']
                players_text = "Server ist derzeit nicht erreichbar"
            
            # UI aktualisieren (im main thread)
            self.root.after(0, lambda: self._update_server_ui(status_text, status_color, players_text))
        
        # In separatem Thread ausführen (nicht blockieren)
        thread = threading.Thread(target=check_status)
        thread.daemon = True
        thread.start()
    
    def _update_server_ui(self, status_text, status_color, players_text):
        """Aktualisiert die Server Status Labels im UI"""
        self.server_status_label.config(text=f"Status: {status_text}", fg=status_color)
        self.server_players_label.config(text=players_text)
    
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
            self.checkbox_connect_label.config(text="☑ Direkt zu CrimsonVeil verbinden", fg=COLORS['crimson_bright'])
            self.log(f"Auto-Connect aktiviert ({self.crimsonveil_server})")
            # Auto-Start auch aktivieren wenn Connect aktiv
            if not self.auto_start_var.get():
                self.auto_start_var.set(True)
                self.checkbox_label.config(text="☑ RedM automatisch starten", fg=COLORS['crimson_bright'])
        else:
            self.checkbox_connect_label.config(text="☐ Direkt zu CrimsonVeil verbinden", fg=COLORS['text_secondary'])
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
        
        # Methode 1: tasklist
        try:
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq TeamSpeak.exe', '/NH'],
                capture_output=True, text=True, timeout=3
            )
            if 'TeamSpeak.exe' in result.stdout:
                return True
        except:
            pass
        
        # Methode 2: ts3client
        try:
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq ts3client_win64.exe', '/NH'],
                capture_output=True, text=True, timeout=3
            )
            if 'ts3client_win64.exe' in result.stdout:
                return True
        except:
            pass
        
        # Methode 3: PowerShell
        try:
            result = subprocess.run(
                ['powershell', '-Command', 'Get-Process | Where-Object {$_.ProcessName -like "*teamspeak*" -or $_.ProcessName -like "*ts3*"} | Select-Object -First 1'],
                capture_output=True, text=True, timeout=3
            )
            if any(x in result.stdout.lower() for x in ['teamspeak', 'ts3client']):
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
        plugins = self.check_ts_voice_plugins()
        
        if plugins['yaca'] and not plugins['saltychat']:
            self.log("⚠️ YACA erkannt! CrimsonVeil benötigt SaltyChat.")
            self.log("   Bitte in TS: Tools → Options → Addons → YACA deaktivieren")
            self.log("   und SaltyChat aktivieren, dann TS neu starten.")
            
            try:
                from tkinter import messagebox
                messagebox.showwarning(
                    "Voice Plugin Hinweis",
                    "YACA (Voice Plugin) erkannt!\n\n"
                    "CrimsonVeil verwendet SaltyChat für Voice-Chat.\n\n"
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
        from tkinter import messagebox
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
            
            messagebox.showinfo(
                "RedM Installation",
                "RedM wird jetzt automatisch installiert.\n\n"
                "Der RedM Launcher wurde gestartet.\n"
                "Bitte warte bis die Installation abgeschlossen ist,\n"
                "dann klicke auf OK."
            )
            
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
            # Fallback: Manuelle Installation
            self.log("   → Fallback: Öffne Download-Seite...")
            import webbrowser
            webbrowser.open("https://redm.net/")
            messagebox.showinfo(
                "RedM Installation",
                "Automatische Installation fehlgeschlagen.\n\n"
                "Die Download-Seite wurde geöffnet.\n"
                "Bitte lade RedM manuell herunter."
            )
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
        from tkinter import messagebox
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
                
                messagebox.showinfo(
                    "TeamSpeak 3 Installation",
                    "TeamSpeak 3 wird jetzt installiert.\n\n"
                    "Bitte bestätige die Admin-Anfrage und warte\n"
                    "bis die Installation abgeschlossen ist."
                )
            else:
                # Bereits Admin, direkt ausführen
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
            import webbrowser
            webbrowser.open("https://www.teamspeak.com/en/downloads/")
            messagebox.showinfo(
                "TeamSpeak 3 Installation",
                f"Automatische Installation fehlgeschlagen.\n\n"
                f"Fehler: {str(e)}\n\n"
                f"Die Download-Seite wurde geöffnet.\n"
                f"Bitte installiere TS3 manuell."
            )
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
                    
                    messagebox.showinfo(
                        "SaltyChat Installation",
                        "SaltyChat wurde erfolgreich installiert!\n\n"
                        "Bitte starte TeamSpeak neu, damit das Plugin geladen wird."
                    )
                    
                    return True
            else:
                self.log("⚠ Kein SaltyChat Download-Link gefunden")
                raise Exception("Kein Download gefunden")
                
        except Exception as e:
            self.log(f"✗ SaltyChat Installation Fehler: {str(e)}")
            import webbrowser
            webbrowser.open("https://github.com/v10networkscom/saltychat-fivem/releases")
            messagebox.showinfo(
                "SaltyChat Installation",
                f"Automatische Installation fehlgeschlagen.\n\n"
                f"Die Release-Seite wurde geöffnet.\n"
                f"Bitte lade das Plugin manuell herunter und entpacke es nach:\n"
                f"{plugins_folder if 'plugins_folder' in dir() else 'TS3/plugins'}"
            )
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
        """Prüft CrimsonVeil Server Status via info.json"""
        import urllib.request
        import json
        
        server_ip = "185.45.149.40"
        ports = [30120, 40120]  # Beide Ports testen
        
        for port in ports:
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
                # Debug logging
                # self.log(f"Port {port}: {str(e)[:50]}")
                continue
        
        return {'online': False, 'players': 0, 'max_players': 0, 'port': None}
    
    def join_crimsonveil(self):
        """Öffnet RedM mit CrimsonVeil Server via redm:// Protocol"""
        import subprocess
        import webbrowser
        import os
        
        server_status = self.get_server_status()
        
        if not server_status['online']:
            self.log("✗ Server ist OFFLINE - Verbindung nicht möglich!")
            return False
        
        port = server_status['port']
        
        # WICHTIG: redm:// für RedM (RDR2), fivem:// wäre für GTA V!
        connect_url = f"redm://connect/185.45.149.40:{port}"
        
        self.log(f"🎮 Verbinde mit CrimsonVeil (RedM)...")
        self.log(f"   URL: {connect_url}")
        
        try:
            # Methode 1: Direkt RedM.exe mit connect argument
            if self.redm_path and self.redm_path.exists():
                self.log(f"   Starte: {self.redm_path}")
                # RedM mit +connect Parameter starten
                subprocess.Popen(
                    [str(self.redm_path), "+connect", f"185.45.149.40:{port}"],
                    shell=False,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
                self.log("✓ RedM gestartet mit Server-Verbindung!")
            else:
                # Fallback: redm:// Protocol Handler
                self.log("   Verwende redm:// Protocol Handler...")
                webbrowser.open(connect_url)
                self.log("✓ Verbindung über Protocol Handler gestartet!")
            
            self.log("   RedM sollte sich jetzt öffnen...")
            return True
        except Exception as e:
            self.log(f"✗ Fehler: {str(e)}")
            return False
    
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
    
    def scan_cache(self):
        """Scannt die Cache-Ordner"""
        # Kitt Overlay starten (v6.1 Animation)
        if not self.kitt_overlay:
            self.kitt_overlay = KittOverlay(self.root)
            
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
        
        # Kitt Overlay schließen (v6.1 Animation Ende)
        if self.kitt_overlay:
            self.kitt_overlay.close()
            self.kitt_overlay = None
        
        if total > 0:
            self.log(f"Total: {format_size(total)}")
        elif found_folders > 0:
            self.log(f"{found_folders} Ordner gefunden, aber leer")
        else:
            self.log("Cache-Ordner nicht vorhanden (ist OK!)")
    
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
            if self.auto_install_redm_var.get() or self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get():
                self.log("═══ INSTALLATIONEN PRÜFEN ═══")
                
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
                        else:
                            self.log("⚠ SaltyChat kann nicht installiert werden - TS3 nicht gefunden")
            
            # Auto-Start: TeamSpeak → Steam → RedM → Auto-Connect
            if self.auto_ts_var.get() or self.auto_steam_var.get() or self.auto_start_var.get() or self.auto_connect_var.get():
                import time
                
                # 1. ERST TeamSpeak starten
                if self.auto_ts_var.get():
                    if not self.is_teamspeak_running():
                        self.log("═══ TEAMSPEAK START ═══")
                        self.log("TeamSpeak wird gestartet...")
                        ts_started = self.start_teamspeak()
                        if not ts_started:
                            self.log("⚠ TeamSpeak konnte nicht gestartet werden!")
                    else:
                        self.log("✓ TeamSpeak läuft bereits")
                    
                    # TS mit CrimsonVeil verbinden (nach Start)
                    # WICHTIG: Nur verbinden wenn TS vom Launcher gestartet wurde
                    if self.auto_ts_connect_var.get() and self.ts_started_by_launcher:
                        self.log("═══ TS VERBINDEN ═══")
                        # YACA/SaltyChat Check
                        self.show_voice_plugin_warning()
                        self.log("Verbinde TeamSpeak mit CrimsonVeil...")
                        import time
                        time.sleep(3)  # Kurz warten bis TS bereit
                        self.connect_teamspeak_to_crimsonveil()
                    elif self.auto_ts_connect_var.get() and not self.ts_started_by_launcher:
                        self.log("ℹ️ TS-Verbindung übersprungen (TS läuft bereits)")
                
                # 2. DANN Steam prüfen/starten
                if self.auto_steam_var.get():
                    if not self.is_steam_running():
                        self.log("═══ STEAM START ═══")
                        self.log("Steam wird gestartet (vor RedM)...")
                        steam_started = self.start_steam()
                        if not steam_started:
                            self.log("⚠ Steam konnte nicht gestartet werden!")
                            self.log("  Versuche RedM trotzdem zu starten...")
                    else:
                        self.log("✓ Steam läuft bereits")
                
                # 3. DANN RedM starten (oder direkt Connect)
                if self.auto_start_var.get() or self.auto_connect_var.get():
                    if self.redm_path:
                        time.sleep(2)
                        
                        # Wenn Auto-Connect aktiv → direkt zu CrimsonVeil verbinden
                        if self.auto_connect_var.get():
                            self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                            self.log("Verbinde direkt mit CrimsonVeil...")
                            self.root.after(0, self.join_crimsonveil)
                        else:
                            # Nur RedM starten
                            self.log("═══ REDM START ═══")
                            self.log("Starte RedM...")
                            self.root.after(0, self._start_redm)
                    else:
                        self.log("✗ RedM Auto-Start aktiviert aber RedM nicht gefunden!")
        
        except Exception as e:
            self.log(f"FEHLER: {str(e)}")
            self.root.after(0, self._on_clear_complete)
    
    def _on_clear_success(self):
        self.scan_cache()
        self.start_btn.config(bg=COLORS['success'], text="✓ CACHE GELOSCHT", state=tk.NORMAL)
        self.refresh_canvas.bind('<Button-1>', lambda e: self.scan_cache())
        
        self.root.after(3000, lambda: (
            self.start_btn.config(bg=COLORS['crimson'], text="🎮 STARTE RP!")
        ))
    
    def _on_clear_complete(self):
        self.scan_cache()
        self.start_btn.config(bg=COLORS['success'], text="✓ CACHE GELOESCHT", state=tk.NORMAL)
        self.refresh_canvas.bind('<Button-1>', lambda e: self.scan_cache())
        
        # Auto-Start nach Cache-Löschung
        if self.auto_start_var.get():
            self.log("Auto-Start aktiviert - starte RedM in 2 Sekunden...")
            self.root.after(2000, self._start_redm)
        else:
            self.root.after(3000, lambda: (
                self.start_btn.config(bg=COLORS['crimson'], text="🎮 STARTE RP!")
            ))
    
    def start_without_cache_clear(self):
        """Startet alles ohne Cache zu löschen"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="⏳ STARTE...", state=tk.DISABLED)
        
        thread = threading.Thread(target=self._start_without_cache_thread)
        thread.daemon = True
        thread.start()
    
    def _start_without_cache_thread(self):
        """Thread-Funktion: Alles außer Cache löschen"""
        try:
            self.log("═" * 40)
            self.log("SCHNELLSTART - CACHE BEHALTEN")
            self.log("═" * 40)
            
            # INSTALLATIONEN ZUERST (falls aktiviert und nicht vorhanden)
            if self.auto_install_redm_var.get() or self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get():
                self.log("═══ INSTALLATIONEN PRÜFEN ═══")
                
                # RedM installieren falls nicht vorhanden
                if self.auto_install_redm_var.get():
                    if not self.redm_path or not self.redm_path.exists():
                        self.install_redm()
                        self.redm_path = self.find_redm()
                    else:
                        self.log("✓ RedM ist bereits installiert")
                
                # TS3 + SaltyChat installieren (kombiniert oder separat)
                if self.auto_install_ts_var.get() or self.auto_install_saltychat_var.get():
                    ts_was_installed = self.ts_path and self.ts_path.exists()
                    
                    # TS3 installieren falls nicht vorhanden UND Checkbox aktiviert
                    if self.auto_install_ts_var.get() and not ts_was_installed:
                        self.install_teamspeak_only()
                        self.ts_path = self.find_teamspeak()
                        ts_was_installed = self.ts_path and self.ts_path.exists()
                    elif ts_was_installed:
                        self.log("✓ TeamSpeak 3 ist bereits installiert")
                    
                    # SaltyChat installieren (auch wenn TS3 schon da ist)
                    if self.auto_install_saltychat_var.get():
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_saltychat_only()
                        else:
                            self.log("⚠ SaltyChat kann nicht installiert werden - TS3 nicht gefunden")
                    else:
                        self.log("✓ TeamSpeak 3 ist bereits installiert")
            
            # Auto-Start: TeamSpeak → Steam → RedM → Auto-Connect
            if self.auto_ts_var.get() or self.auto_steam_var.get() or self.auto_start_var.get() or self.auto_connect_var.get():
                import time
                
                # 1. ERST TeamSpeak starten
                if self.auto_ts_var.get():
                    if not self.is_teamspeak_running():
                        self.log("═══ TEAMSPEAK START ═══")
                        self.log("TeamSpeak wird gestartet...")
                        ts_started = self.start_teamspeak()
                        if not ts_started:
                            self.log("⚠ TeamSpeak konnte nicht gestartet werden!")
                    else:
                        self.log("✓ TeamSpeak läuft bereits")
                    
                    # TS mit CrimsonVeil verbinden (nach Start)
                    # WICHTIG: Nur verbinden wenn TS vom Launcher gestartet wurde
                    if self.auto_ts_connect_var.get() and self.ts_started_by_launcher:
                        self.log("═══ TS VERBINDEN ═══")
                        # YACA/SaltyChat Check
                        self.show_voice_plugin_warning()
                        self.log("Verbinde TeamSpeak mit CrimsonVeil...")
                        time.sleep(3)
                        self.connect_teamspeak_to_crimsonveil()
                    elif self.auto_ts_connect_var.get() and not self.ts_started_by_launcher:
                        self.log("ℹ️ TS-Verbindung übersprungen (TS läuft bereits)")
                
                # 2. DANN Steam prüfen/starten
                if self.auto_steam_var.get():
                    if not self.is_steam_running():
                        self.log("═══ STEAM START ═══")
                        self.log("Steam wird gestartet (vor RedM)...")
                        steam_started = self.start_steam()
                        if not steam_started:
                            self.log("⚠ Steam konnte nicht gestartet werden!")
                            self.log("  Versuche RedM trotzdem zu starten...")
                    else:
                        self.log("✓ Steam läuft bereits")
                
                # 3. DANN RedM starten (oder direkt Connect)
                if self.auto_start_var.get() or self.auto_connect_var.get():
                    if self.redm_path:
                        time.sleep(2)
                        
                        # Wenn Auto-Connect aktiv → direkt zu CrimsonVeil verbinden
                        if self.auto_connect_var.get():
                            self.log("═══ AUTO-CONNECT CRIMSONVEIL ═══")
                            self.log("Verbinde direkt mit CrimsonVeil...")
                            self.root.after(0, self.join_crimsonveil)
                        else:
                            # Nur RedM starten
                            self.log("═══ REDM START ═══")
                            self.log("Starte RedM...")
                            self.root.after(0, self._start_redm)
                    else:
                        self.log("✗ RedM Auto-Start aktiviert aber RedM nicht gefunden!")
            
            self.log("═" * 40)
            self.log("✓ SCHNELLSTART ABGESCHLOSSEN")
            self.log("═" * 40)
            
            self.root.after(0, self._on_keep_cache_complete)
            
        except Exception as e:
            self.log(f"FEHLER: {str(e)}")
            self.root.after(0, self._on_keep_cache_complete)
    
    def _on_keep_cache_complete(self):
        """Callback wenn Cache-beibehalten Start fertig"""
        self.keep_cache_btn.config(bg=COLORS['success'], text="✓ GESTARTET", state=tk.NORMAL)
        
        self.root.after(3000, lambda: (
            self.keep_cache_btn.config(bg=COLORS['bg_panel'], text="⚡ STARTE MIT CACHE")
        ))
    
    def _trigger_connect(self):
        """Löst Verbindung zu CrimsonVeil aus via cmd"""
        try:
            import subprocess
            server = "185.45.149.40:40120"
            connect_url = f"redm://connect/{server}"
            self.log(f"Trigger Connect: {connect_url}")
            # cmd /c start ist zuverlaessiger
            subprocess.Popen(
                ['cmd', '/c', 'start', '', connect_url],
                shell=False,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            self.log("✓ Server-Connect ausgeloest!")
            self.log("Fenster schließt in 5 Sekunden...")
            self.root.after(5000, self.root.quit)
        except Exception as e:
            self.log(f"✗ Connect fehlgeschlagen: {str(e)}")
            import traceback
            self.log(traceback.format_exc())
    
    def _set_redm_last_server(self):
        """Setzt CrimsonVeil als 'Letzter Server' in RedM's Config"""
        try:
            import configparser
            import os
            
            # CitizenFX.ini Pfad
            citizenfx_ini = Path(os.environ.get('LOCALAPPDATA', '')) / "RedM" / "RedM.app" / "CitizenFX.ini"
            
            if not citizenfx_ini.exists():
                self.log(f"✗ CitizenFX.ini nicht gefunden: {citizenfx_ini}")
                return
            
            self.log(f"Bearbeite: {citizenfx_ini}")
            
            # Config lesen (mit erweitertem Parser)
            config = configparser.ConfigParser()
            config.optionxform = str  # Case-sensitive keys
            config.read(citizenfx_ini)
            
            # Sicherstellen dass [Game] Sektion existiert
            if not config.has_section('Game'):
                config.add_section('Game')
                self.log("  [Game] Sektion erstellt")
            
            # CrimsonVeil als LastServer setzen (OHNE http://)
            crimsonveil_server = "185.45.149.40:40120"
            config.set('Game', 'LastServer', crimsonveil_server)
            config.set('Game', 'lastserver', crimsonveil_server)  # Beide Varianten
            
            # Auch andere relevante Keys setzen
            config.set('Game', 'autoconnect', '1')
            
            # Config speichern
            with open(citizenfx_ini, 'w') as f:
                config.write(f)
            
            self.log(f"✓ Letzter Server gesetzt: {crimsonveil_server}")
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
        
        if self.redm_path and self.redm_path.exists():
            try:
                self.log(f"Starte RedM: {self.redm_path}")
                subprocess.Popen(
                    [str(self.redm_path)],
                    shell=True,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
                self.log("✓ RedM gestartet!")
                self.log("Fenster schließt in 5 Sekunden...")
                self.root.after(5000, self.root.quit)
                    
            except Exception as e:
                self.log(f"✗ Start fehlgeschlagen: {str(e)}")
                import traceback
                self.log(traceback.format_exc())
        else:
            self.log(f"✗ RedM Pfad nicht gefunden: {self.redm_path}")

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
