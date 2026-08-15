import re
import shutil
from pathlib import Path
from PIL import Image

src = 'K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py'
dst = 'K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py'
shutil.copyfile(src, dst)

with open(dst, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Branding Header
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
        
        if BRANDING.get('logo_path') and __import__('os').path.exists(BRANDING['logo_path']):
            try:
                from PIL import Image, ImageTk
                img = Image.open(BRANDING['logo_path'])
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
            except: pass'''
)

# 2. Server Auswahl Panel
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
        
        # RedM Dropdown
        server_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        server_sel_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(server_sel_frame, text="RedM Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        self.server_combo = ttk.Combobox(server_sel_frame, values=[s['name'] for s in SERVER_CONFIG] if isinstance(SERVER_CONFIG, list) else [], state="readonly", width=30)
        self.server_combo.pack(side=tk.LEFT, padx=10)
        if isinstance(SERVER_CONFIG, list) and SERVER_CONFIG: self.server_combo.set(SERVER_CONFIG[0]['name'])
        self.server_combo.bind("<<ComboboxSelected>>", lambda e: self.update_server_status())
        
        add_srv_btn = tk.Button(server_sel_frame, text="➕ / 🔍", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_server)
        add_srv_btn.pack(side=tk.LEFT)
        
        # TS Dropdown
        ts_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        ts_sel_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(ts_sel_frame, text="TS Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        ts_cfg_list = CONFIG.get('teamspeak_servers', [])
        if not ts_cfg_list and 'teamspeak' in CONFIG:
            ts_cfg_list = [{'name': 'Standard TS', 'host': CONFIG['teamspeak']['host'], 'port': CONFIG['teamspeak']['port']}]
            CONFIG['teamspeak_servers'] = ts_cfg_list
            
        self.ts_combo = ttk.Combobox(ts_sel_frame, values=[s['name'] for s in ts_cfg_list], state="readonly", width=30)
        self.ts_combo.pack(side=tk.LEFT, padx=10)
        if ts_cfg_list: self.ts_combo.set(ts_cfg_list[0]['name'])
            
        add_ts_btn = tk.Button(ts_sel_frame, text="➕", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_ts_server)
        add_ts_btn.pack(side=tk.LEFT)
        
        # Status Label
        self.server_status_label = tk.Label(self.server_content, text="Status: Prüfe...", bg=COLORS['bg_panel'], fg=COLORS['text_secondary'], font=('Arial', 10))
        self.server_status_label.pack(anchor=tk.W, pady=2)
        self.server_players_label = tk.Label(self.server_content, text="Spieler: -", bg=COLORS['bg_panel'], fg=COLORS['text_muted'], font=('Arial', 9))
        self.server_players_label.pack(anchor=tk.W)
'''
panel_regex = re.compile(r'# ═══════════════════════════════════════════════════════════════════════\s*# SERVER STATUS PANEL - CRIMSONVEIL.*?(?=# ═══════════════════════════════════════════════════════════════════════)', re.DOTALL)
content = panel_regex.sub(new_server_panel, content, count=1)

# 3. YACA Option
content = content.replace('self.auto_install_saltychat_var = tk.BooleanVar(value=False)', 'self.auto_install_saltychat_var = tk.BooleanVar(value=False)\n        self.auto_install_yaca_var = tk.BooleanVar(value=False)')
install_panel_replacement = r'''self.create_install_check(install_content, "SaltyChat installieren", self.auto_install_saltychat_var)
        self.create_install_check(install_content, "YACA Plugin installieren", self.auto_install_yaca_var)
        
        def on_yaca_toggle(*args):
            if self.auto_install_yaca_var.get(): self.auto_install_saltychat_var.set(False)
        def on_salty_toggle(*args):
            if self.auto_install_saltychat_var.get(): self.auto_install_yaca_var.set(False)
        self.auto_install_yaca_var.trace_add("write", on_yaca_toggle)
        self.auto_install_saltychat_var.trace_add("write", on_salty_toggle)'''
content = content.replace('self.create_install_check(install_content, "SaltyChat installieren", self.auto_install_saltychat_var)', install_panel_replacement)

# 4. Logo Button
logo_btn_code = '''        
        # Logo Auswahl
        logo_frame = tk.Frame(self.options_content, bg=COLORS['bg_panel'])
        logo_frame.pack(fill=tk.X, padx=15, pady=5)
        tk.Label(logo_frame, text="Custom Logo:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        tk.Button(logo_frame, text="Bild auswählen", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], command=getattr(self, 'change_custom_logo', lambda: None)).pack(side=tk.LEFT, padx=10)
'''
opt_regex = re.compile(r'self\.options_header_label\.bind\("<Button-1>", lambda e: self\.toggle_panel\(\'options\'\)\)\s*self\.options_content = tk\.Frame.*?pack\(fill=tk\.X\)', re.DOTALL)
content = opt_regex.sub(lambda m: m.group(0) + logo_btn_code, content, count=1)

# 5. Connect Modifikation (RedM + TS)
content = content.replace(
'''                    self.log("═══ REDM START ═══")
                    self.log(f"RedM wird gestartet und verbindet mit {SERVER_CONFIG[0]['name']}...")''',
'''                    self.log("═══ REDM START ═══")
                    redm_selected_name = getattr(self, 'server_combo', None) and self.server_combo.get()
                    selected_server = next((s for s in SERVER_CONFIG if s['name'] == redm_selected_name), SERVER_CONFIG[0])
                    self.log(f"RedM wird gestartet und verbindet mit {selected_server['name']}...")''')

content = content.replace(
'''                            ip = SERVER_CONFIG[0]['host']
                            port = SERVER_CONFIG[0]['port']''',
'''                            ip = selected_server['host']
                            port = selected_server['port']''')

content = content.replace(
'''                    if self.auto_ts_var.get():
                        if not self.is_teamspeak_running():
                            self.log("═══ TEAMSPEAK START ═══")
                            self.log("TeamSpeak wird gestartet...")
                            
                            import subprocess
                            ts_ip = CONFIG['teamspeak']['host']
                            ts_port = CONFIG['teamspeak']['port']
                            ts_nickname = self.ts_name_var.get().strip() or "CrimsonVeil_Player"
                            
                            ts_cmd = f'ts3server://{ts_ip}?port={ts_port}&nickname={ts_nickname}'
                            
                            if self.ts_path and self.ts_path.exists():
                                subprocess.Popen([str(self.ts_path), ts_cmd])
                            else:
                                os.startfile(ts_cmd)''',
'''                    if self.auto_ts_var.get():
                        if not self.is_teamspeak_running():
                            self.log("═══ TEAMSPEAK START ═══")
                            if hasattr(self, '_switch_voice_plugin'): self._switch_voice_plugin()
                            self.log("TeamSpeak wird gestartet...")
                            
                            import subprocess
                            ts_selected_name = getattr(self, 'ts_combo', None) and self.ts_combo.get()
                            ts_cfg_list = CONFIG.get('teamspeak_servers', [])
                            if not ts_cfg_list and 'teamspeak' in CONFIG:
                                ts_cfg_list = [{'name': 'Standard', 'host': CONFIG['teamspeak']['host'], 'port': CONFIG['teamspeak']['port']}]
                            ts_server = next((s for s in ts_cfg_list if s['name'] == ts_selected_name), ts_cfg_list[0]) if ts_cfg_list else None
                            
                            ts_ip = ts_server['host'] if ts_server else CONFIG['teamspeak']['host']
                            ts_port = ts_server['port'] if ts_server else CONFIG['teamspeak']['port']
                            ts_nickname = self.ts_name_var.get().strip() or "ZauberPoets_Player"
                            
                            ts_cmd = f'ts3server://{ts_ip}?port={ts_port}&nickname={ts_nickname}'
                            
                            if self.ts_path and self.ts_path.exists():
                                subprocess.Popen([str(self.ts_path), ts_cmd])
                            else:
                                os.startfile(ts_cmd)''')

content = content.replace(
'''                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_saltychat_only()''', '''                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_saltychat_only()
                    
                    if getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get():
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            if hasattr(self, 'install_yaca_only'): self.install_yaca_only()''')

# 6. Neue Methoden hinzufügen (YACA, Status)
# Ich füge sie in der Klasse ein, indem ich `def main():` suche und davor platziere
methods = '''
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
                ts_cfg_list = CONFIG.setdefault('teamspeak_servers', [])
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
        import webbrowser, json, urllib.request
        from pathlib import Path
        answer = messagebox.askyesnocancel("Server suchen", "Ja = Im Webbrowser suchen (Cfx.re)\\nNein = Direkt IP:Port oder Join Code eingeben\\nAbbrechen = Schliessen")
        if answer is True:
            webbrowser.open("https://servers.redm.gg/")
            return
        elif answer is False:
            code = simpledialog.askstring("Server hinzufügen", "Gib Cfx Join-Code (z.B. a1b2c3) ODER IP:Port ein:")
            if not code: return
            
            ip = None
            port = 30120
            sv_name = "Custom Server"
            
            # API Request falls CFX Code
            if not ':' in code:
                try:
                    self.log("Löse CFX Code auf...")
                    url = f"https://servers-frontend.fivem.net/api/servers/single/{code}"
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=5) as r:
                        data = json.loads(r.read().decode())['Data']
                        sv_name = data.get('hostname', 'Custom Server')
                        # Meist steht die IP im connectEndPoints Array
                        eps = data.get('connectEndPoints', [])
                        if eps:
                            ip_port = eps[0].split(':')
                            ip = ip_port[0]
                            if len(ip_port) > 1: port = int(ip_port[1])
                except Exception as e:
                    messagebox.showerror("Fehler", f"Konnte CFX Code nicht auflösen: {e}")
                    return
            else:
                ip, port_str = code.split(':')
                port = int(port_str)
                sv_name = f"Custom: {ip}"
                
            if ip:
                new_entry = {'name': sv_name, 'host': ip, 'port': port, 'info_port': port}
                SERVER_CONFIG.append(new_entry)
                self.server_combo['values'] = [s['name'] for s in SERVER_CONFIG]
                self.server_combo.set(new_entry['name'])
                config_file = Path(__file__).parent / "zauberpoets_config.json"
                with open(config_file, 'r', encoding='utf-8') as f: cfg = json.load(f)
                cfg['servers'] = SERVER_CONFIG
                with open(config_file, 'w', encoding='utf-8') as f: json.dump(cfg, f, indent=2, ensure_ascii=False)
                self.update_server_status()

    def install_yaca_only(self):
        import tempfile, zipfile, urllib.request
        from pathlib import Path
        from tkinter import messagebox
        self.log("═══ YACA PLUGIN AUTO-INSTALLATION ═══")
        if not self.ts_path or not self.ts_path.exists(): return False
        try:
            ts_folder = self.ts_path.parent
            plugins_folder = ts_folder / "plugins"
            plugins_folder.mkdir(parents=True, exist_ok=True)
            
            api_url = "https://api.github.com/repos/yaca-systems/yaca-voice/releases/latest"
            req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
            d_url = None
            try:
                with urllib.request.urlopen(req, timeout=5) as r:
                    data = __import__('json').loads(r.read().decode())
                    for a in data.get('assets', []):
                        if 'plugin' in a['name'].lower():
                            d_url = a['browser_download_url']
                            break
            except: pass
            
            if not d_url:
                import webbrowser
                webbrowser.open("https://yaca.systems")
                return False
                
            y_file = Path(tempfile.gettempdir()) / "yaca.ts3_plugin"
            import subprocess
            subprocess.run(["powershell", "-Command", f"Invoke-WebRequest -Uri '{d_url}' -OutFile '{y_file}'"], check=True)
            with zipfile.ZipFile(y_file, 'r') as z: z.extractall(plugins_folder)
            try: y_file.unlink()
            except: pass
            messagebox.showinfo("YACA", "YACA wurde erfolgreich installiert!\\nBitte starte TeamSpeak neu.")
            return True
        except Exception as e:
            self.log(f"✗ YACA Fehler: {e}")
            return False

    def _switch_voice_plugin(self):
        if not self.ts_path or not self.ts_path.exists(): return
        plugins_folder = self.ts_path.parent / "plugins"
        if not plugins_folder.exists(): return
        uy = getattr(self, 'auto_install_yaca_var', __import__('tkinter').BooleanVar(value=False)).get()
        us = getattr(self, 'auto_install_saltychat_var', __import__('tkinter').BooleanVar(value=False)).get()
        def sps(n, e):
            for f in plugins_folder.glob(f"*{n}*"):
                if f.is_file():
                    p = str(f)
                    d = p.endswith(".disabled")
                    try:
                        if e and d: f.rename(p[:-9])
                        elif not e and not d: f.rename(p + ".disabled")
                    except: pass
        if uy:
            sps("yaca", True); sps("saltychat", False)
        elif us:
            sps("saltychat", True); sps("yaca", False)
'''
# Einfügen vor def main()
content = content.replace('def main():', methods + '\ndef main():')

# 7. Die STATUS UPDATE Funktion reparieren, robuster machen (CrimsonVeil kompatibel!)
old_update_status_regex = re.compile(r'    def update_server_status\(self\):.*?(?=\n    def _update_server_ui)', re.DOTALL)

robust_status = '''    def update_server_status(self):
        selected_name = getattr(self, 'server_combo', None) and self.server_combo.get()
        if not selected_name: return
        server = next((s for s in SERVER_CONFIG if s['name'] == selected_name), SERVER_CONFIG[0])
        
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
'''
content = old_update_status_regex.sub(robust_status, content, count=1)

with open(dst, 'w', encoding='utf-8') as f:
    f.write(content)

print("ALL REFACTORING DONE")

# ═══════════════════════════════════════════════════════════════════════
# DESKTOP ICON PICKER - User can choose custom EXE icon
# ═══════════════════════════════════════════════════════════════════════
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
    from PIL import Image

    def pick_desktop_icon():
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        file_path = filedialog.askopenfilename(
            title="Wähle dein Desktop-Icon für die EXE",
            filetypes=[("Icon Files", "*.ico"), ("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        root.destroy()
        if not file_path:
            return

        icon_src = Path(file_path)
        icon_dst = Path(__file__).parent / "zauberpoets.ico"
        spec_path = Path(__file__).parent / "zauberpoets_launcher.spec"

        try:
            img = Image.open(icon_src)
            img.save(icon_dst, format="ICO", sizes=[(256, 256)])
        except Exception as e:
            messagebox.showerror("Icon Fehler", f"Konnte Icon nicht konvertieren: {e}")
            return

        if spec_path.exists():
            text = spec_path.read_text(encoding='utf-8')
            text = text.replace(
                "icon=['k:\\\\Dundee Extern\\\\tools\\\\crimson_launcher\\\\zauberpoets.ico']",
                f"icon=['{str(spec_path.parent / 'zauberpoets.ico').replace(chr(92), '\\\\')}']"
            )
            spec_path.write_text(text, encoding='utf-8')

        messagebox.showinfo("Icon gespeichert", f"Icon wurde gespeichert unter:\n{icon_dst}\n\nBaue die EXE neu, um es zu übernehmen.")

except Exception as e:
    print(f"Icon picker Fehler: {e}")
