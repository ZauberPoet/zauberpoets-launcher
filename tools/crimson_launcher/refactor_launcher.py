# refactor_launcher.py
import re

file_path = 'K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Branding Header anpassen
content = content.replace(
    '''        # CrimsonVeil Logo - Mond Symbol wie im Screenshot
        logo_text = tk.Label(
            header,
            text="☽",
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 48)
        )
        logo_text.pack(pady=(5, 0))''',
    '''        # ZauberPoets Logo - Custom
        self.logo_label = tk.Label(
            header,
            text=ICONS.get('logo_symbol', '✦'),
            bg=COLORS['bg_dark'],
            fg=COLORS['crimson_bright'],
            font=('Arial', 48)
        )
        self.logo_label.pack(pady=(5, 0))
        
        # Load image if logo_path is set in config
        if BRANDING.get('logo_path') and os.path.exists(BRANDING['logo_path']):
            try:
                from PIL import Image, ImageTk
                img = Image.open(BRANDING['logo_path'])
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
            except Exception as e:
                print(f"Fehler beim Laden des Logos: {e}")'''
)

# 2. Server Auswahl Panel umbauen
old_server_panel = '''        # ═══════════════════════════════════════════════════════════════════════
        # SERVER STATUS PANEL - CRIMSONVEIL
        # ═══════════════════════════════════════════════════════════════════════'''
new_server_panel = '''        # ═══════════════════════════════════════════════════════════════════════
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
        
        # Dropdown / Suche für Server
        server_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        server_sel_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(server_sel_frame, text="Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        self.server_combo = ttk.Combobox(
            server_sel_frame, 
            values=[s['name'] for s in SERVER_CONFIG] if isinstance(SERVER_CONFIG, list) else [SERVER_CONFIG.get('name', 'CRIMSONVEIL')],
            state="readonly",
            width=30
        )
        self.server_combo.pack(side=tk.LEFT, padx=10)
        if isinstance(SERVER_CONFIG, list) and SERVER_CONFIG:
            self.server_combo.set(SERVER_CONFIG[0]['name'])
        
        self.server_combo.bind("<<ComboboxSelected>>", lambda e: self.update_server_status())
        
        add_srv_btn = tk.Button(server_sel_frame, text="➕", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_server)
        add_srv_btn.pack(side=tk.LEFT)
        
        # Status Label
        self.server_status_label = tk.Label(
            self.server_content,
            text="Status: Prüfe...",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=('Arial', 10)
        )
        self.server_status_label.pack(anchor=tk.W, pady=2)
        
        # Players Label
        self.server_players_label = tk.Label(
            self.server_content,
            text="Spieler: -",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=('Arial', 9)
        )
        self.server_players_label.pack(anchor=tk.W)
        
        '''

# Finde das alte Server Panel und ersetze es
panel_regex = re.compile(r'# ═══════════════════════════════════════════════════════════════════════\s*# SERVER STATUS PANEL - CRIMSONVEIL.*?(?=# ═══════════════════════════════════════════════════════════════════════)', re.DOTALL)
content = panel_regex.sub(new_server_panel, content, count=1)

# 3. YACA Install Option in der Init anlegen
content = content.replace('self.auto_install_saltychat_var = tk.BooleanVar(value=False)', 'self.auto_install_saltychat_var = tk.BooleanVar(value=False)\n        self.auto_install_yaca_var = tk.BooleanVar(value=False)')

# 4. YACA Checkbox ins UI einfügen (INSTALLATION PANEL)
install_panel_replacement = r'''self.create_install_check(install_content, "SaltyChat installieren", self.auto_install_saltychat_var)
        self.create_install_check(install_content, "YACA Plugin installieren", self.auto_install_yaca_var)
        
        # Exklusivität sicherstellen
        def on_yaca_toggle(*args):
            if self.auto_install_yaca_var.get():
                self.auto_install_saltychat_var.set(False)
        def on_salty_toggle(*args):
            if self.auto_install_saltychat_var.get():
                self.auto_install_yaca_var.set(False)
        self.auto_install_yaca_var.trace_add("write", on_yaca_toggle)
        self.auto_install_saltychat_var.trace_add("write", on_salty_toggle)'''
content = content.replace('self.create_install_check(install_content, "SaltyChat installieren", self.auto_install_saltychat_var)', install_panel_replacement)

# Schreibe zurück
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)
print("Basic UI Refactoring done.")
