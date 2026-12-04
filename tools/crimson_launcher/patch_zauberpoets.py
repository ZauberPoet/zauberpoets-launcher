#!/usr/bin/env python3
import re

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove borderless window setup
content = content.replace(
    """        self.root.configure(bg=COLORS['bg_dark'])
        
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
        
        # Build UI""",
    """        self.root.configure(bg=COLORS['bg_dark'])
        
        # Standard Windows Window
        self.root.resizable(True, True)
        
        # Center window
        self.center_window()
        
        # Status
        self.cache_sizes = {}
        self.total_size = 0
        self.redm_path = None
        self.cache_vars = {}  # Für selektive Checkboxes
        self.autostart_enabled_var = tk.BooleanVar(value=AutostartManager.is_in_autostart())
        
        # TS Username laden
        self.config = load_config()
        self.ts_username_var = tk.StringVar(value=self.config.get('ts_username', ''))
        
        # TS Tracking für Skip-Logik
        self.ts_started_by_launcher = False
        
        # Symmetrische Ränder & Features aus v6.1
        self.border_top = 5
        self.border_side = 2
        self.border_bottom = 2
        self.launcher_concealed = True # Startet standardmäßig verschleiert
        self.kitt_overlay = None

        # Build UI"""
)

# 2. Remove custom titlebar method
content = content.replace(
    """    def create_custom_title_bar(self):
        \"\"\"Erstellt schöne CI-Title Bar statt hässlichem Windows-Rahmen\"\"\"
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
        \"\"\"Minimiert das Fenster\"\"\"
        self.root.update_idletasks()
        self.root.withdraw()
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.update_idletasks()
        self.root.overrideredirect(True)
        self.root.deiconify()
    
    def toggle_maximize(self):
        \"\"\"Maximiert oder restored das Fenster\"\"\"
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
        \"\"\"Schließt das Fenster\"\"\"
        self.root.destroy()
    
    def save_ts_username(self):""",
    "    def save_ts_username(self):"
)

# 3. Remove drag and resize methods
lines = content.split('\n')
new_lines = []
skip = False
for line in lines:
    if '    def start_drag(self, event):' in line:
        skip = True
        continue
    if skip and '    def center_window(self):' in line:
        skip = False
        new_lines.append(line)
        continue
    if skip:
        continue
    new_lines.append(line)
content = '\n'.join(new_lines)

# 4. Update Kitt overlay colors
content = content.replace(
    """class KittOverlay(tk.Toplevel):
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
            "Sichere " + SERVER_CONFIG['name'] + "...",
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
        
    def close(self):""",
    """class KittOverlay(tk.Toplevel):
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
        self.frame = tk.Frame(self, bg=COLORS['bg_dark'], bd=2, relief=tk.SOLID, highlightbackground=COLORS['crimson'], highlightthickness=1)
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
        
    def close(self):"""
)

# 5. Update build_ui header section
content = content.replace(
    """        # ═══════════════════════════════════════════════════════════════════════
        # HEADER SECTION
        # ═══════════════════════════════════════════════════════════════════════
        header = tk.Frame(content, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, pady=(0, 10))
        
        # ZauberPoets Logo - Custom
        self.logo_label = tk.Label(
            header,
            text=ICONS.get('logo_symbol', '✦'),
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 48)
        )
        self.logo_label.pack(pady=(5, 0))
        
        if BRANDING.get('logo_path') and __import__('os').path.exists(BRANDING['logo_path']):
            try:
                from PIL import Image, ImageTk
                img = Image.open(BRANDING['logo_path'])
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
            text=BRANDING['title'],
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
        ts_panel.pack(fill=tk.X, pady=(0, 15))""",
    """        # ═══════════════════════════════════════════════════════════════════════
        # HEADER SECTION WITH WEB BUTTONS
        # ═══════════════════════════════════════════════════════════════════════
        header = tk.Frame(content, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, pady=(0, 10))
        
        # Top row: Logo/Title on left, WEBSEITE/DISCORD on right
        top_row = tk.Frame(header, bg=COLORS['bg_dark'])
        top_row.pack(fill=tk.X)
        
        # ZauberPoets Logo - Custom
        self.logo_label = tk.Label(
            top_row,
            text=ICONS.get('logo_symbol', '☽'),
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 36)
        )
        self.logo_label.pack(side=tk.LEFT, padx=(10, 5))
        
        if BRANDING.get('logo_path') and __import__('os').path.exists(BRANDING['logo_path']):
            try:
                from PIL import Image, ImageTk
                img = Image.open(BRANDING['logo_path'])
                img = img.resize((60, 60), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
            except: pass
        
        # Title and subtitle on left
        title_frame = tk.Frame(top_row, bg=COLORS['bg_dark'])
        title_frame.pack(side=tk.LEFT, padx=(5, 0), pady=5)
        
        self.title_label = tk.Label(
            title_frame,
            text=BRANDING['title'],
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 22, 'bold')
        )
        self.title_label.pack(anchor=tk.W)
        
        self.subtitle_label = tk.Label(
            title_frame,
            text=BRANDING.get('subtitle', 'OFFIZIELLER LAUNCHER'),
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        )
        self.subtitle_label.pack(anchor=tk.W)
        
        # WEBSEITE and DISCORD buttons on right
        web_frame = tk.Frame(top_row, bg=COLORS['bg_dark'])
        web_frame.pack(side=tk.RIGHT, padx=10)
        
        webseite_btn = tk.Button(
            web_frame,
            text="🌐 WEBSEITE",
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=('Arial', 9, 'bold'),
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor='hand2',
            command=lambda: __import__('webbrowser').open("https://zauberpoets.de")
        )
        webseite_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        discord_btn = tk.Button(
            web_frame,
            text="💬 DISCORD",
            bg=COLORS['crimson'],
            fg=COLORS['text_light'],
            font=('Arial', 9, 'bold'),
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor='hand2',
            command=lambda: __import__('webbrowser').open("https://discord.gg/zauberpoets")
        )
        discord_btn.pack(side=tk.LEFT)
        
        # Decorative line
        top_line = tk.Frame(header, bg=COLORS['crimson'], height=2)
        top_line.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        # Quote text (moved from Kitt overlay)
        self.quote_label = tk.Label(
            header,
            text="1895. Nicht jeder ist für dieses Land bestimmt. Der Schleier wirkt - auch wenn du ihn nicht siehst.",
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10, 'italic')
        )
        self.quote_label.pack(pady=(5, 0))
        
        # Progress dots indicator
        self.progress_frame = tk.Frame(header, bg=COLORS['bg_dark'])
        self.progress_frame.pack(pady=(8, 0))
        
        self.progress_dots = []
        for i in range(5):
            dot = tk.Canvas(self.progress_frame, bg=COLORS['bg_dark'], width=10, height=10, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=3)
            circle = dot.create_oval(1, 1, 9, 9, fill=COLORS['border'], outline='')
            self.progress_dots.append((dot, circle))
        
        # Status text
        self.status_label = tk.Label(
            header,
            text="Bereit",
            bg=COLORS['bg_dark'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        self.status_label.pack(pady=(5, 0))
        
        # Conceal Button (v6.1 Feature)
        self.hide_all_btn = tk.Button(
            header,
            text="Launcher verschleiern!",
            bg=COLORS['crimson'],
            fg=COLORS['text_light'],
            font=('Arial', 11, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.toggle_conceal
        )
        self.hide_all_btn.pack(pady=(15, 0))
        
        # ═══════════════════════════════════════════════════════════════════════
        # START BUTTONS - DIREKT UNTER STATUS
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
                fg=COLORS['gold'],
                relief=tk.SUNKEN
            )
        
        def on_start_leave(event):
            self.start_btn.config(
                bg=COLORS['crimson'],
                fg=COLORS['text_light'],
                relief=tk.RAISED
            )
        
        self.start_btn.bind('<Enter>', on_start_hover)
        self.start_btn.bind('<Leave>', on_start_leave)
        
        # Hover-Effekt für CACHE BEHALTEN Button
        def on_keep_hover(event):
            self.keep_cache_btn.config(
                bg=COLORS['bg_hover'],
                fg=COLORS['crimson_bright'],
                relief=tk.SUNKEN
            )
        
        def on_keep_leave(event):
            self.keep_cache_btn.config(
                bg=COLORS['bg_card'],
                fg=COLORS['text_primary'],
                relief=tk.RAISED
            )
        
        self.keep_cache_btn.bind('<Enter>', on_keep_hover)
        self.keep_cache_btn.bind('<Leave>', on_keep_leave)
        
        # Tooltips für Buttons
        ToolTip(self.start_btn, "Löscht Cache und startet RedM + TeamSpeak")
        ToolTip(self.keep_cache_btn, "Startet RedM ohne Cache zu löschen")
        
        # ═══════════════════════════════════════════════════════════════════════
        # TEAMSPEAK USERNAME PANEL
        # ═══════════════════════════════════════════════════════════════════════
        ts_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        ts_panel.pack(fill=tk.X, pady=(0, 15))"""
)

# 6. Update initial_conceal_setup
content = content.replace(
    """    def initial_conceal_setup(self):
        \"\"\"Initiales Einklappen beim Programmstart\"\"\"
        self.toggle_all_panels(expand=False)
        if hasattr(self, 'hide_all_btn'):
            self.hide_all_btn.config(
                text="✧ Launcher entschleiern!", 
                bg='#2e7d32' # Kräftiges Grün
            )
        # Tooltip Text Update - falls vorhanden
        self.adjust_window_height()""",
    """    def initial_conceal_setup(self):
        \"\"\"Initiales Einklappen beim Programmstart\"\"\"
        self.toggle_all_panels(expand=False)
        if hasattr(self, 'hide_all_btn'):
            self.hide_all_btn.config(
                text="Launcher entschleiern!", 
                bg=COLORS['success_bright']
            )
        self.progress_step = 0
        self.animate_progress_dots()
        self.adjust_window_height()"""
)

# 7. Update toggle_conceal
content = content.replace(
    """    def toggle_conceal(self):
        \"\"\"Toggle zwischen Verschleiern und Entschleiern\"\"\"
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
        
        self.adjust_window_height()""",
    """    def toggle_conceal(self):
        \"\"\"Toggle zwischen Verschleiern und Entschleiern\"\"\"
        self.launcher_concealed = not self.launcher_concealed
        
        if self.launcher_concealed:
            self.toggle_all_panels(expand=False)
            self.hide_all_btn.config(
                text="Launcher entschleiern!", 
                bg=COLORS['success_bright']
            )
        else:
            self.toggle_all_panels(expand=True)
            self.hide_all_btn.config(
                text="Launcher verschleiern!", 
                bg=COLORS['crimson']
            )
        
        self.adjust_window_height()
    
    def update_progress_dots(self, active_index):
        \"\"\"Aktualisiert die Progress Dots\"\"\"
        if not hasattr(self, 'progress_dots'):
            return
        for i, (dot, circle) in enumerate(self.progress_dots):
            if i == active_index:
                dot.itemconfig(circle, fill=COLORS['crimson_bright'])
            else:
                dot.itemconfig(circle, fill=COLORS['border'])
    
    def animate_progress_dots(self):
        \"\"\"Animiert die Progress Dots\"\"\"
        if not hasattr(self, 'progress_dots'):
            return
        if not self.launcher_concealed:
            self.progress_step = getattr(self, 'progress_step', 0) + 1
            self.progress_step = self.progress_step % len(self.progress_dots)
            self.update_progress_dots(self.progress_step)
        self.root.after(200, self.animate_progress_dots)
    
    def set_status(self, text, color=None):
        \"\"\"Setzt den Status-Text\"\"\"
        if hasattr(self, 'status_label'):
            self.status_label.config(
                text=text,
                fg=color or COLORS['text_muted']
            )"""
)

# 8. Remove duplicate server panel
content = content.replace(
    """        self.server_players_label.pack(anchor=tk.W)
# ═══════════════════════════════════════════════════════════════════════
        server_panel = tk.Frame(content, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        server_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Panel header
        server_header = tk.Frame(server_panel, bg=COLORS['accent'])
        server_header.pack(fill=tk.X)
        
        tk.Label(
            server_header,
            text="🌐 " + SERVER_CONFIG['name'] + " SERVER",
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
        start_section.pack(fill=tk.X, pady=(0, 15))""",
    """        self.server_players_label.pack(anchor=tk.W)
        
        # ═══════════════════════════════════════════════════════════════════════
        # START BUTTONS - DIREKT UNTER SERVER STATUS
        # ═══════════════════════════════════════════════════════════════════════
        start_section = tk.Frame(content, bg=COLORS['bg_dark'])
        start_section.pack(fill=tk.X, pady=(0, 15))"""
)

# 9. Update scan_cache to use new status/progress
content = content.replace(
    """    def scan_cache(self):
        \"\"\"Scannt die Cache-Ordner\"\"\"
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
            self.log("Cache-Ordner nicht vorhanden (ist OK!)")""",
    """    def scan_cache(self):
        \"\"\"Scannt die Cache-Ordner\"\"\"
        # Kitt Overlay starten (v6.1 Animation)
        if not self.kitt_overlay:
            self.kitt_overlay = KittOverlay(self.root)
        
        self.set_status("Scanne Cache...", COLORS['crimson_bright'])
        self.update_progress_dots(0)
        self.log("Scanne Cache...")
        
        total = 0
        found_folders = 0
        
        for idx, folder_info in enumerate(CACHE_FOLDERS):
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
            
            self.update_progress_dots(idx % len(self.progress_dots) if hasattr(self, 'progress_dots') else 0)
        
        self.total_size = total
        self.total_label.config(text=format_size(total))
        
        # Kitt Overlay schließen (v6.1 Animation Ende)
        if self.kitt_overlay:
            self.kitt_overlay.close()
            self.kitt_overlay = None
        
        if total > 0:
            self.log(f"Total: {format_size(total)}")
            self.set_status(f"Cache: {format_size(total)}", COLORS['success_bright'])
        elif found_folders > 0:
            self.log(f"{found_folders} Ordner gefunden, aber leer")
            self.set_status("Bereit", COLORS['text_muted'])
        else:
            self.log("Cache-Ordner nicht vorhanden (ist OK!)")
            self.set_status("Bereit", COLORS['success_bright'])"""
)

# 10. Remove scrollbar drag bindings
content = content.replace(
    """        # Bind scrollbar thumb dragging - auch auf scrollbar_frame
        self.scrollbar_thumb.bind('<Button-1>', self.start_scroll_drag)
        self.scrollbar_thumb.bind('<B1-Motion>', self.on_scroll_drag)
        scrollbar_frame.bind('<Button-1>', lambda e: self.start_scroll_drag(e))
        scrollbar_frame.bind('<B1-Motion>', lambda e: self.on_scroll_drag(e))
        
        # Content frame for all UI elements""",
    """        # Content frame for all UI elements"""
)

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('All patches applied')
