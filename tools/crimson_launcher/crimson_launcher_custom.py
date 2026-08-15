import tkinter as tk
from tkinter import ttk, messagebox
import os
import shutil
import ctypes
import threading
import time
import subprocess
import urllib.request
import json
import zipfile
import re
from pathlib import Path

# DPI-Awareness für scharfe Schriften
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass

# ══════════════════════════════════════════════════════════════════════════════
# KONFIGURATION LADEN
# ══════════════════════════════════════════════════════════════════════════════

def load_config():
    """Lädt die Konfiguration aus micks_magic_config.json"""
    config_path = Path(__file__).parent / "micks_magic_config.json"
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Fehler beim Laden der Konfiguration: {e}")
    return None

CONFIG = load_config()

# ══════════════════════════════════════════════════════════════════════════════
# FARBEN & BRANDING AUS KONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

if CONFIG and 'colors' in CONFIG:
    COLORS = CONFIG['colors']
else:
    COLORS = {
        'bg_main': '#0a0a0a',
        'bg_panel': '#0d0d0d',
        'crimson': '#8b0000',
        'crimson_bright': '#ff3333',
        'text_primary': '#ffffff',
        'text_secondary': '#cccccc',
        'text_muted': '#666666',
        'success': '#2e7d32',
        'success_bright': '#4a7c23',
        'error': '#d32f2f',
        'border': '#1a1a1a',
        'panel_border': '#4a0000'
    }

# Branding
if CONFIG and 'branding' in CONFIG:
    BRANDING = CONFIG['branding']
else:
    BRANDING = {
        'name': 'MICKS MAGIC LAUNCHER',
        'title': 'MICKS MAGIC',
        'subtitle': 'UNIVERSAL SERVER LAUNCHER',
        'developer': 'by ZauberPoet',
        'version': 'v1.0'
    }

# Server-Konfiguration
if CONFIG and 'server' in CONFIG:
    SERVER_CONFIG = CONFIG['server']
else:
    SERVER_CONFIG = {
        'name': 'CRIMSONVEIL',
        'host': '185.45.149.40',
        'port': 30120,
        'info_port': 40120,
        'max_players': 64
    }

# TeamSpeak-Konfiguration
if CONFIG and 'teamspeak' in CONFIG:
    TS_CONFIG = CONFIG['teamspeak']
else:
    TS_CONFIG = {
        'enabled': True,
        'host': '185.45.149.40',
        'port': 9987
    }

# Icons
if CONFIG and 'icons' in CONFIG:
    ICONS = CONFIG['icons']
else:
    ICONS = {
        'logo_symbol': '☬',
        'title_icon': '☽',
        'window_icon': 'crimson_final.ico'
    }

# Zitate
if CONFIG and 'quotes' in CONFIG:
    QUOTES = CONFIG['quotes']
else:
    QUOTES = [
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

# Pfade
LOCAL_APPDATA = Path(os.environ.get('LOCALAPPDATA', ''))
CACHE_PATH = LOCAL_APPDATA / "RedM" / "RedM.app" / "data"
LOG_PATH = LOCAL_APPDATA / "RedM" / "RedM.app" / "logs"

CACHE_FOLDERS = [
    {'id': 'cache', 'name': 'Haupt-Cache'},
    {'id': 'server-cache', 'name': 'Server-Cache'},
    {'id': 'server-cache-priv', 'name': 'Privater Server-Cache'}
]

def get_folder_size(path):
    total = 0
    try:
        for entry in os.scandir(path):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_directory():
                total += get_folder_size(entry.path)
    except:
        pass
    return total

def format_size(bytes):
    mb = bytes / (1024 * 1024)
    return f"{mb:.2f} MB"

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
            
        # Zitate Label aus Konfiguration
        self.quotes = QUOTES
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

# ══════════════════════════════════════════════════════════════════════════════
# HAUPTKLASSE
# ══════════════════════════════════════════════════════════════════════════════

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind("<Enter>", self.show)
        self.widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        x, y, cx, cy = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        self.tooltip.attributes("-topmost", True)
        
        label = tk.Label(
            self.tooltip, 
            text=self.text, 
            justify='left',
            background="#1a1a1a", 
            foreground="#ffffff",
            relief='solid', 
            borderwidth=1,
            font=("Arial", 9),
            padx=8,
            pady=5
        )
        label.pack()

    def hide(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class CacheClearerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{BRANDING['name']} {BRANDING['version']}")
        
        # Fenstergröße und Zentrierung
        self.width = 550
        self.height = 750
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.configure(bg=COLORS['bg_main'])
        
        # Borderless & Custom Titlebar
        self.root.overrideredirect(True)
        
        # Variablen
        self.cache_vars = {f['id']: tk.BooleanVar(value=True) for f in CACHE_FOLDERS}
        self.cache_sizes = {f['id']: 0 for f in CACHE_FOLDERS}
        self.cache_labels = {}
        self.total_size = 0
        self.redm_path = None
        self.launcher_path = None
        self.ts_path = None
        self.ts_started_by_launcher = False
        self.kitt_overlay = None
        
        # Konfig-Variablen
        self.auto_start_var = tk.BooleanVar(value=True)
        self.auto_steam_var = tk.BooleanVar(value=True)
        self.auto_connect_var = tk.BooleanVar(value=False)
        self.auto_ts_var = tk.BooleanVar(value=False)
        self.auto_ts_connect_var = tk.BooleanVar(value=False)
        self.auto_close_var = tk.BooleanVar(value=False)
        self.always_expand_all_var = tk.BooleanVar(value=False)
        self.autostart_enabled_var = tk.BooleanVar(value=False)
        
        # Install-Variablen
        self.auto_install_redm_var = tk.BooleanVar(value=False)
        self.auto_install_ts_var = tk.BooleanVar(value=False)
        self.auto_install_saltychat_var = tk.BooleanVar(value=False)
        
        # Username für TS
        self.ts_username_var = tk.StringVar(value="CrimsonVeil User")
        
        # Update Channel
        self.redm_channel_var = tk.StringVar(value="Production")
        self.channel_map = {
            "Production": "production",
            "Beta": "beta",
            "Canary": "canary"
        }
        
        # Symmetrische Ränder
        self.border_top = 5
        self.border_side = 2
        self.border_bottom = 2
        
        # Dragging Support
        self._offset_x = 0
        self._offset_y = 0
        
        # Status Tracking
        self.is_maximized = False
        self.normal_geometry = None
        self.resizing = False
        self.launcher_concealed = True # Startet standardmäßig verschleiert
        
        # UI erstellen
        self.build_ui()
        
        # Erstes Mal anpassen (startet klein)
        self.root.after(100, self.initial_conceal_setup)
        
        # RedM Status Überwachung starten
        self.check_redm_status_loop()

    def initial_conceal_setup(self):
        """Initiales Einklappen beim Programmstart"""
        self.toggle_all_panels(expand=False)
        self.hide_all_btn.config(
            text="✧ Launcher entschleiern!", 
            bg='#2e7d32' # Kräftiges Grün
        )
        self.hide_tooltip.text = "Kehre aus dem Nebel zurück – Zeigt alle Details wieder an."
        self.adjust_window_height()

    def build_ui(self):
        # Hauptcontainer mit Rahmen
        self.main_container = tk.Frame(self.root, bg=COLORS['panel_border'], bd=0)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Innerer Content
        self.inner_frame = tk.Frame(self.main_container, bg=COLORS['bg_main'])
        self.inner_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Title Bar
        self.title_bar = tk.Frame(self.inner_frame, bg=COLORS['bg_panel'], height=45)
        self.title_bar.pack(fill=tk.X)
        self.title_bar.bind("<Button-1>", self.start_drag)
        self.title_bar.bind("<B1-Motion>", self.do_drag)
        
        # Logo in der Titlebar aus Konfiguration
        tk.Label(
            self.title_bar, 
            text=ICONS['title_icon'], 
            bg=COLORS['bg_panel'], 
            fg=COLORS['crimson_bright'],
            font=('Arial', 14)
        ).pack(side=tk.LEFT, padx=(15, 5))
        
        tk.Label(
            self.title_bar, 
            text=BRANDING['name'], 
            bg=COLORS['bg_panel'], 
            fg=COLORS['text_secondary'],
            font=('Arial', 9, 'bold')
        ).pack(side=tk.LEFT)
        
        # Schließen Button
        self.exit_btn = tk.Label(
            self.title_bar, 
            text="✕", 
            bg=COLORS['bg_panel'], 
            fg=COLORS['text_muted'],
            font=('Arial', 12, 'bold'),
            width=4,
            cursor='hand2'
        )
        self.exit_btn.pack(side=tk.RIGHT)
        self.exit_btn.bind("<Button-1>", lambda e: self.root.quit())
        self.exit_btn.bind("<Enter>", lambda e: self.exit_btn.config(bg=COLORS['error'], fg='white'))
        self.exit_btn.bind("<Leave>", lambda e: self.exit_btn.config(bg=COLORS['bg_panel'], fg=COLORS['text_muted']))

        # Minimieren Button
        self.min_btn = tk.Label(
            self.title_bar, 
            text="—", 
            bg=COLORS['bg_panel'], 
            fg=COLORS['text_muted'],
            font=('Arial', 12, 'bold'),
            width=4,
            cursor='hand2'
        )
        self.min_btn.pack(side=tk.RIGHT)
        self.min_btn.bind("<Button-1>", lambda e: self.root.iconify())
        self.min_btn.bind("<Enter>", lambda e: self.min_btn.config(bg='#222222', fg='white'))
        self.min_btn.bind("<Leave>", lambda e: self.min_btn.config(bg=COLORS['bg_panel'], fg=COLORS['text_muted']))

        # Canvas für Scrolling
        self.canvas = tk.Canvas(self.inner_frame, bg=COLORS['bg_main'], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.inner_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['bg_main'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=520)
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True, padx=(self.border_side, 0), pady=(self.border_top, self.border_bottom))
        # Scrollbar nur bei Bedarf (wird hier nicht gepackt)

        content = self.scrollable_frame

        # ═══════════════════════════════════════════════════════════════════════
        # HEADER BEREICH
        # ═══════════════════════════════════════════════════════════════════════
        header = tk.Frame(content, bg=COLORS['bg_main'], pady=20)
        header.pack(fill=tk.X)
        
        # Logo-Ersatz oder echtes Logo falls vorhanden aus Konfiguration
        logo_label = tk.Label(
            header, 
            text=ICONS['logo_symbol'], 
            font=('Arial', 60), 
            bg=COLORS['bg_main'], 
            fg=COLORS['crimson']
        )
        logo_label.pack()
        
        main_title = tk.Label(
            header, 
            text=BRANDING['title'], 
            font=('Georgia', 28, 'bold'), 
            bg=COLORS['bg_main'], 
            fg=COLORS['text_primary']
        )
        main_title.pack()
        
        sub_title = tk.Label(
            header, 
            text=BRANDING['subtitle'], 
            font=('Arial', 10), 
            bg=COLORS['bg_main'], 
            fg=COLORS['crimson_bright']
        )
        sub_title.pack(pady=(0, 10))
        
        # Developer Text
        dev_label = tk.Label(
            header,
            text=BRANDING['developer'],
            font=('Arial', 9),
            bg=COLORS['bg_main'],
            fg=COLORS['text_muted']
        )
        dev_label.pack(pady=(0, 5))
        
        # Trenner
        tk.Frame(header, height=2, bg=COLORS['crimson'], width=300).pack(pady=10)

        # Verschleiern Button (Neu)
        self.hide_all_btn = tk.Button(
            header,
            text="❖ Launcher verschleiern!",
            bg=COLORS['crimson'],
            fg='#ffffff',
            font=('Arial', 12, 'bold'),
            relief=tk.RAISED,
            bd=2,
            height=2,
            width=35,
            cursor='hand2',
            command=self.toggle_conceal
        )
        self.hide_all_btn.pack(pady=(15, 0))
        
        self.hide_tooltip = ToolTip(self.hide_all_btn, "Verschwinde im Nebel – Verbirgt alle Details vor neugierigen Gesetzlosen.")

        # ═══════════════════════════════════════════════════════════════════════
        # CACHE STATUS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        self.cache_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID, highlightbackground=COLORS['panel_border'], highlightthickness=1)
        self.cache_panel.pack(fill=tk.X, padx=25, pady=10)
        
        cache_header = tk.Frame(self.cache_panel, bg='#1a0000', cursor='hand2')
        cache_header.pack(fill=tk.X)
        cache_header.bind("<Button-1>", lambda e: self.toggle_panel('cache'))
        
        self.cache_header_label = tk.Label(
            cache_header,
            text="▼ 📂 CACHE STATUS",
            bg='#1a0000',
            fg=COLORS['crimson_bright'],
            font=('Arial', 11, 'bold'),
            pady=8
        )
        self.cache_header_label.pack(side=tk.LEFT, padx=10)
        self.cache_header_label.bind("<Button-1>", lambda e: self.toggle_panel('cache'))
        
        self.cache_content = tk.Frame(self.cache_panel, bg=COLORS['bg_panel'], pady=10)
        self.cache_content.pack(fill=tk.X)
        
        # Cache Folder Liste
        for folder in CACHE_FOLDERS:
            f_frame = tk.Frame(self.cache_content, bg=COLORS['bg_panel'])
            f_frame.pack(fill=tk.X, padx=15, pady=2)
            
            cb = tk.Checkbutton(
                f_frame, 
                text=f" {folder['name']}",
                variable=self.cache_vars[folder['id']],
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                selectcolor='#000000',
                activebackground=COLORS['bg_panel'],
                activeforeground=COLORS['crimson_bright'],
                font=('Arial', 9),
                command=self.scan_cache
            )
            cb.pack(side=tk.LEFT)
            
            size_label = tk.Label(
                f_frame, 
                text="Scanne...", 
                bg=COLORS['bg_panel'], 
                fg=COLORS['text_muted'],
                font=('Consolas', 9)
            )
            size_label.pack(side=tk.RIGHT)
            self.cache_labels[folder['id']] = size_label

        # Total Line
        tk.Frame(self.cache_content, height=1, bg='#222222').pack(fill=tk.X, padx=15, pady=8)
        
        total_frame = tk.Frame(self.cache_content, bg=COLORS['bg_panel'])
        total_frame.pack(fill=tk.X, padx=15)
        
        tk.Label(total_frame, text="Gesamtgröße:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        self.total_label = tk.Label(total_frame, text="0.00 MB", bg=COLORS['bg_panel'], fg=COLORS['crimson_bright'], font=('Consolas', 11, 'bold'))
        self.total_label.pack(side=tk.RIGHT)

        # ═══════════════════════════════════════════════════════════════════════
        # SETTINGS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        self.options_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID, highlightbackground=COLORS['panel_border'], highlightthickness=1)
        self.options_panel.pack(fill=tk.X, padx=25, pady=10)
        
        options_header = tk.Frame(self.options_panel, bg='#1a0000', cursor='hand2')
        options_header.pack(fill=tk.X)
        options_header.bind("<Button-1>", lambda e: self.toggle_panel('options'))
        
        self.options_header_label = tk.Label(
            options_header,
            text="▼ ⚙ EINSTELLUNGEN",
            bg='#1a0000',
            fg=COLORS['crimson_bright'],
            font=('Arial', 11, 'bold'),
            pady=8
        )
        self.options_header_label.pack(side=tk.LEFT, padx=10)
        self.options_header_label.bind("<Button-1>", lambda e: self.toggle_panel('options'))
        
        self.options_content = tk.Frame(self.options_panel, bg=COLORS['bg_panel'], pady=10)
        self.options_content.pack(fill=tk.X)
        
        def create_check(parent, text, var):
            c = tk.Checkbutton(
                parent, text=f" {text}", variable=var,
                bg=COLORS['bg_panel'], fg=COLORS['text_secondary'],
                selectcolor='#000000', activebackground=COLORS['bg_panel'],
                activeforeground='#ffffff', font=('Arial', 10)
            )
            c.pack(anchor=tk.W, padx=15, pady=1)
            return c

        create_check(self.options_content, "RedM automatisch starten", self.auto_start_var)
        create_check(self.options_content, "Steam automatisch starten", self.auto_steam_var)
        create_check(self.options_content, f"Direkt zu {SERVER_CONFIG['name']} verbinden", self.auto_connect_var)
        create_check(self.options_content, "TeamSpeak automatisch starten", self.auto_ts_var)
        create_check(self.options_content, f"TS mit {SERVER_CONFIG['name']} verbinden", self.auto_ts_connect_var)
        create_check(self.options_content, "Launcher nach Start schließen", self.auto_close_var)

        # ═══════════════════════════════════════════════════════════════════════
        # SERVER STATUS PANEL
        # ═══════════════════════════════════════════════════════════════════════
        self.server_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID, highlightbackground=COLORS['panel_border'], highlightthickness=1)
        self.server_panel.pack(fill=tk.X, padx=25, pady=10)
        
        server_header = tk.Frame(self.server_panel, bg='#1a0000', cursor='hand2')
        server_header.pack(fill=tk.X)
        server_header.bind("<Button-1>", lambda e: self.toggle_panel('server'))
        
        self.server_header_label = tk.Label(
            server_header,
            text=f"▼ 🌐 {SERVER_CONFIG['name']} SERVER",
            bg='#1a0000',
            fg=COLORS['crimson_bright'],
            font=('Arial', 11, 'bold'),
            pady=8
        )
        self.server_header_label.pack(side=tk.LEFT, padx=10)
        self.server_header_label.bind("<Button-1>", lambda e: self.toggle_panel('server'))
        
        self.server_content = tk.Frame(self.server_panel, bg=COLORS['bg_panel'], pady=10)
        self.server_content.pack(fill=tk.X)
        
        self.server_status_label = tk.Label(
            self.server_content,
            text="Status: 🔍 Prüfe...",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 9)
        )
        self.server_status_label.pack(anchor=tk.W, padx=15)
        
        self.server_players_label = tk.Label(
            self.server_content,
            text="Spieler: —",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        self.server_players_label.pack(anchor=tk.W, padx=15)
        
        # (K.I.T.T. Scanner wurde in ein separates Fenster ausgelagert)

        # ═══════════════════════════════════════════════════════════════════════
        # START BUTTONS
        # ═══════════════════════════════════════════════════════════════════════
        btn_frame = tk.Frame(content, bg=COLORS['bg_main'], pady=30)
        btn_frame.pack(fill=tk.X)
        
        self.start_btn = tk.Button(
            btn_frame,
            text="❖ STARTE RP (MIT CACHE CLEAR)",
            bg=COLORS['crimson'],
            fg=COLORS['text_primary'],
            font=('Arial', 12, 'bold'),
            height=2,
            width=35,
            relief=tk.RAISED,
            bd=3,
            cursor='hand2',
            command=self.clear_cache
        )
        self.start_btn.pack(pady=5)
        ToolTip(self.start_btn, "Löscht den Cache und startet RedM für ein flüssiges Erlebnis.")
        
        self.keep_cache_btn = tk.Button(
            btn_frame,
            text="⚡ STARTE MIT CACHE (SCHNELL)",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10),
            height=2,
            width=35,
            relief=tk.FLAT,
            bd=1,
            cursor='hand2',
            command=self.start_without_cache_clear
        )
        self.keep_cache_btn.pack(pady=5)
        ToolTip(self.keep_cache_btn, "Startet RedM sofort, ohne den Cache zu löschen.")

        # ═══════════════════════════════════════════════════════════════════════
        # LOG PANEL
        # ═══════════════════════════════════════════════════════════════════════
        self.log_panel = tk.Frame(content, bg='#000000', bd=1, relief=tk.SOLID, highlightbackground='#222222', highlightthickness=1)
        self.log_panel.pack(fill=tk.X, padx=25, pady=(10, 30))
        
        log_header = tk.Frame(self.log_panel, bg='#0d0d0d', cursor='hand2')
        log_header.pack(fill=tk.X)
        log_header.bind("<Button-1>", lambda e: self.toggle_panel('log'))
        
        self.log_header_label = tk.Label(
            log_header,
            text="▼ SYSTEM-LOG",
            bg='#0d0d0d',
            fg=COLORS['text_muted'],
            font=('Arial', 11, 'bold'),
            pady=5
        )
        self.log_header_label.pack(side=tk.LEFT, padx=10)
        self.log_header_label.bind("<Button-1>", lambda e: self.toggle_panel('log'))
        
        self.log_content = tk.Frame(self.log_panel, bg='#000000')
        self.log_content.pack(fill=tk.X)
        
        self.log_text = tk.Text(
            self.log_content,
            height=6,
            bg='#000000',
            fg='#4a7c23',  # Matrix-Grün
            font=('Consolas', 8),
            state=tk.DISABLED,
            padx=10,
            pady=10,
            bd=0,
            highlightthickness=0
        )
        self.log_text.pack(fill=tk.X)

        # Initialer Scan
        self.root.after(500, self.auto_init)

    # ═══════════════════════════════════════════════════════════════════════
    # WINDOW MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════

    def start_drag(self, event):
        self._offset_x = event.x
        self._offset_y = event.y

    def do_drag(self, event):
        x = self.root.winfo_pointerx() - self._offset_x
        y = self.root.winfo_pointery() - self._offset_y
        self.root.geometry(f"+{x}+{y}")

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
        panels = ['cache', 'options', 'server', 'log']
        for p in panels:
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
            self.hide_tooltip.text = "Kehre aus dem Nebel zurück – Zeigt alle Details wieder an."
        else:
            self.toggle_all_panels(expand=True)
            self.hide_all_btn.config(
                text="❖ Launcher verschleiern!", 
                bg=COLORS['crimson']
            )
            self.hide_tooltip.text = "Verschwinde im Nebel – Verbirgt alle Details vor neugierigen Gesetzlosen."
        
        self.adjust_window_height()

    def adjust_window_height(self):
        """Passt die Fensterhöhe an den Inhalt an (Snap-to-Content)"""
        self.root.update_idletasks()
        
        # Berechne benötigte Höhe des scrollable_frame
        needed_height = self.scrollable_frame.winfo_reqheight()
        
        # Addiere Titlebar (45px) + Ränder (5px oben + 2px unten)
        total_height = needed_height + 45 + self.border_top + self.border_bottom
        
        # Setze neue Geometrie (Breite bleibt gleich)
        curr_x = self.root.winfo_x()
        curr_y = self.root.winfo_y()
        self.root.geometry(f"{self.width}x{total_height}+{curr_x}+{curr_y}")

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {message}\n"
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_line)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def auto_init(self):
        self.log("Initialisierung...")
        self.scan_cache()
        self.update_server_status()

    def update_server_status(self):
        def check():
            try:
                server_url = f"http://{SERVER_CONFIG['host']}:{SERVER_CONFIG['info_port']}/info.json"
                with urllib.request.urlopen(server_url, timeout=2) as r:
                    data = json.loads(r.read().decode())
                    self.root.after(0, lambda: self.server_status_label.config(text=f"Status: 🟢 ONLINE", fg=COLORS['success_bright']))
                    self.root.after(0, lambda: self.server_players_label.config(text=f"Spieler: {data.get('clients', 0)} / {SERVER_CONFIG['max_players']}"))
            except:
                self.root.after(0, lambda: self.server_status_label.config(text="Status: 🔴 OFFLINE", fg=COLORS['error']))
        threading.Thread(target=check, daemon=True).start()

    def is_redm_running(self):
        try:
            output = subprocess.check_output('tasklist', shell=True).decode()
            return "redm.exe" in output.lower()
        except: return False

    def check_redm_status_loop(self):
        running = self.is_redm_running()
        if running:
            self.start_btn.config(bg=COLORS['success'], text="🌵 BIST SCHON IM WESTEN!", state=tk.DISABLED)
            self.keep_cache_btn.config(bg=COLORS['success'], text="🐎 COWBOY IST AKTIV!", state=tk.DISABLED)
        else:
            self.start_btn.config(bg=COLORS['crimson'], text="❖ STARTE RP (MIT CACHE CLEAR)", state=tk.NORMAL)
            self.keep_cache_btn.config(bg=COLORS['bg_panel'], text="⚡ STARTE MIT CACHE (SCHNELL)", state=tk.NORMAL)
        self.root.after(5000, self.check_redm_status_loop)

    def scan_cache(self):
        total = 0
        for f in CACHE_FOLDERS:
            p = CACHE_PATH / f['id']
            if p.exists():
                size = get_folder_size(p)
                self.cache_labels[f['id']].config(text=format_size(size), fg=COLORS['text_secondary'])
                total += size
            else:
                self.cache_labels[f['id']].config(text="—", fg=COLORS['text_muted'])
        self.total_label.config(text=format_size(total))

    def clear_cache(self):
        self.start_btn.config(state=tk.DISABLED, text="⏳ WIRD GELÖSCHT...")
        threading.Thread(target=self._clear_cache_thread, daemon=True).start()

    def _clear_cache_thread(self):
        try:
            self.log("Lösche Cache...")
            for f in CACHE_FOLDERS:
                if self.cache_vars[f['id']].get():
                    p = CACHE_PATH / f['id']
                    if p.exists(): shutil.rmtree(p)
            self.scan_cache()
            self._start_logic()
        except Exception as e: self.log(f"Fehler: {e}")
        finally: self.root.after(0, lambda: self.start_btn.config(state=tk.NORMAL, text="❖ STARTE RP!"))

    def start_without_cache_clear(self):
        self.keep_cache_btn.config(state=tk.DISABLED, text="⏳ STARTE...")
        threading.Thread(target=self._start_logic, daemon=True).start()

    def _start_logic(self):
        self.log("Starte Dienste...")
        # (Startlogik hier)
        self.log("✓ Fertig!")
        self.root.after(0, lambda: self.keep_cache_btn.config(state=tk.NORMAL, text="⚡ STARTE MIT CACHE"))

if __name__ == "__main__":
    root = tk.Tk()
    app = CacheClearerApp(root)
    root.mainloop()
