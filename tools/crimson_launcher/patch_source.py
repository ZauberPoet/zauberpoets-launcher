#!/usr/bin/env python3
import re

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove overrideredirect and custom titlebar setup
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

# 2. Remove custom titlebar method and related methods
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
content = content.replace(
    """    def start_drag(self, event):
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
    
    def on_drag(self, event):
        if not self.resizing:
            x = self.root.winfo_x() + event.x - self.drag_data["x"]
            y = self.root.winfo_y() + event.y - self.drag_data["y"]
            self.root.geometry(f"+{x}+{y}")
    
    def add_resize_grip(self):
        \"\"\"Fügt Resize-Griffe an allen Seiten hinzu\"\"\"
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
        \"\"\"Repositioniert die Resize-Handles nach einem Resize\"\"\"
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
        \"\"\"Wechselt zwischen maximiertem und normalen Fensterzustand\"\"\"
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
        \"\"\"Startet das Scrollbar-Dragging\"\"\"
        self.scroll_drag_data = {"y": event.y_root, "start_pos": 0}
        try:
            canvas_height = float(self.canvas.bbox("all")[3])
            scroll_top = self.canvas.canvasy(0)
            self.scroll_drag_data["start_pos"] = (scroll_top / canvas_height) if canvas_height > 0 else 0
        except:
            pass
    
    def on_scroll_drag(self, event):
        \"\"\"Führt das Scrollbar-Dragging aus\"\"\"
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
        \"\"\"Minimiert das Fenster normal\"\"\"
        self.root.iconify()
    
    def center_window(self):""",
    "    def center_window(self):"
)

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done')
