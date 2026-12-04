import re

file_path = 'K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. UI: TS Server Dropdown einfügen im Server Panel
# Finde das Ende vom RedM Server Panel
redm_panel_end_regex = re.compile(r'self\.server_players_label = tk\.Label\(.*?\n        self\.server_players_label\.pack\(anchor=tk\.W\)\n', re.DOTALL)

ts_panel_code = '''
        # Dropdown / Suche für TS Server
        ts_sel_frame = tk.Frame(self.server_content, bg=COLORS['bg_panel'])
        ts_sel_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(ts_sel_frame, text="TS Server:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        # Load TS servers from config
        ts_cfg_list = CONFIG.get('teamspeak_servers', [])
        if not ts_cfg_list and 'teamspeak' in CONFIG:
            ts_cfg_list = [{'name': 'Standard TS', 'host': CONFIG['teamspeak']['host'], 'port': CONFIG['teamspeak']['port']}]
            CONFIG['teamspeak_servers'] = ts_cfg_list
            
        self.ts_combo = ttk.Combobox(
            ts_sel_frame, 
            values=[s['name'] for s in ts_cfg_list],
            state="readonly",
            width=30
        )
        self.ts_combo.pack(side=tk.LEFT, padx=10)
        if ts_cfg_list:
            self.ts_combo.set(ts_cfg_list[0]['name'])
            
        add_ts_btn = tk.Button(ts_sel_frame, text="➕", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], bd=0, cursor='hand2', command=self.add_custom_ts_server)
        add_ts_btn.pack(side=tk.LEFT)
'''

content = redm_panel_end_regex.sub(lambda m: m.group(0) + ts_panel_code, content, count=1)

# 2. update_server_status erweitern mit Timer und add_custom_ts_server hinzufügen
# Ersetze die gesamte update_server_status Methode von Zeile 3453
old_update_status_regex = re.compile(r'    def update_server_status\(self\):.*?import threading\n        threading\.Thread\(target=check, daemon=True\)\.start\(\)', re.DOTALL)

new_update_status = '''    def add_custom_ts_server(self):
        from tkinter import simpledialog
        import json
        from pathlib import Path
        new_server = simpledialog.askstring("TS Server hinzufügen", "Gib die TS IP:Port ein (z.B. 127.0.0.1:9987):")
        if new_server:
            try:
                ip, port = new_server.split(':')
                port = int(port)
                new_entry = {'name': f"Custom TS: {ip}", 'host': ip, 'port': port}
                
                # Get current TS servers
                ts_cfg_list = CONFIG.get('teamspeak_servers', [])
                ts_cfg_list.append(new_entry)
                CONFIG['teamspeak_servers'] = ts_cfg_list
                
                # Update Dropdown
                self.ts_combo['values'] = [s['name'] for s in ts_cfg_list]
                self.ts_combo.set(new_entry['name'])
                
                # Save to config
                config_file = Path(__file__).parent / "zauberpoets_config.json"
                with open(config_file, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                cfg['teamspeak_servers'] = ts_cfg_list
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(cfg, f, indent=2, ensure_ascii=False)
                    
                self.log(f"Custom TS Server {ip} hinzugefügt.")
            except Exception as e:
                from tkinter import messagebox
                messagebox.showerror("Fehler", "Ungültiges Format. Bitte IP:Port verwenden.")

    def update_server_status(self):
        selected_name = self.server_combo.get()
        server = next((s for s in SERVER_CONFIG if s['name'] == selected_name), SERVER_CONFIG[0])
        
        # Schedule next update
        if hasattr(self, '_status_timer'):
            self.root.after_cancel(self._status_timer)
            
        def check():
            import urllib.request, json
            try:
                url = f"http://{server['host']}:{server.get('info_port', server['port'])}/info.json"
                with urllib.request.urlopen(url, timeout=2) as r:
                    data = json.loads(r.read().decode())
                    self.root.after(0, lambda: self.server_status_label.config(text=f"Status: 🟢 ONLINE", fg=COLORS['success_bright']))
                    self.root.after(0, lambda: self.server_players_label.config(text=f"Spieler: {data.get('clients', 0)} / {data.get('sv_maxclients', server.get('max_players', 64))}"))
            except Exception as e:
                self.root.after(0, lambda: self.server_status_label.config(text="Status: 🔴 OFFLINE", fg=COLORS['error']))
                self.root.after(0, lambda: self.server_players_label.config(text="Spieler: -", fg=COLORS['text_muted']))
                
        import threading
        threading.Thread(target=check, daemon=True).start()
        # Live Update every 10 seconds
        self._status_timer = self.root.after(10000, self.update_server_status)'''

content = old_update_status_regex.sub(new_update_status, content, count=1)

# 3. Den Connect Prozess anpassen, um den in Combobox ausgewählten Server zu verwenden (statt dem ersten in CONFIG)
# Wir suchen nach den Stellen, wo TS3 und RedM gestartet werden.
# In _start_without_cache_thread:
# TS Connection string: ts3server://185.45.149.40?port=9987
content = content.replace(
'''                    if self.auto_ts_var.get():
                        if not self.is_teamspeak_running():
                            self.log("═══ TEAMSPEAK START ═══")
                            self._switch_voice_plugin()  # NEU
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
                            self._switch_voice_plugin()  # NEU
                            self.log("TeamSpeak wird gestartet...")
                            
                            import subprocess
                            # Hole ausgewählten TS Server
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

# RedM Verbindungsstring:
# In _start_without_cache_thread:
# self.log("═══ REDM START ═══")
# self.log(f"RedM wird gestartet und verbindet mit {SERVER_CONFIG[0]['name']}...")
content = content.replace(
'''                    self.log("═══ REDM START ═══")
                    self.log(f"RedM wird gestartet und verbindet mit {SERVER_CONFIG[0]['name']}...")''',
'''                    self.log("═══ REDM START ═══")
                    
                    # Hole ausgewählten RedM Server
                    redm_selected_name = getattr(self, 'server_combo', None) and self.server_combo.get()
                    selected_server = next((s for s in SERVER_CONFIG if s['name'] == redm_selected_name), SERVER_CONFIG[0])
                    
                    self.log(f"RedM wird gestartet und verbindet mit {selected_server['name']}...")''')

# RedM subprocess start
content = content.replace(
'''                        try:
                            # Wir können RedM per URL-Protokoll starten: fivem://connect/IP:PORT
                            ip = SERVER_CONFIG[0]['host']
                            port = SERVER_CONFIG[0]['port']
                            redm_url = f"fivem://connect/{ip}:{port}"''',
'''                        try:
                            # Wir können RedM per URL-Protokoll starten: fivem://connect/IP:PORT
                            ip = selected_server['host']
                            port = selected_server['port']
                            redm_url = f"fivem://connect/{ip}:{port}"''')

# Check, falls _start_without_cache_thread nicht die einzige Stelle ist, in `connect_to_server` / `_trigger_connect` gibt es manchmal ähnliche Dinge
# Da dies eine kleine, maßgeschneiderte Launcher-App ist, haben wir nur den Play-Button.

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("TS Dropdown Refactoring done.")
