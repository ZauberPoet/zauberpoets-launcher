import re

file_path = 'K:\\Dundee Extern\\tools\\crimson_launcher\\zauberpoets_launcher.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Logo Auswahl in OPTIONS PANEL einfügen
logo_btn_code = '''        
        # Logo Auswahl
        logo_frame = tk.Frame(self.options_content, bg=COLORS['bg_panel'])
        logo_frame.pack(fill=tk.X, padx=15, pady=5)
        tk.Label(logo_frame, text="Custom Logo:", bg=COLORS['bg_panel'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        tk.Button(logo_frame, text="Bild auswählen", bg=COLORS['bg_panel'], fg=COLORS['text_primary'], command=self.change_custom_logo).pack(side=tk.LEFT, padx=10)
'''

# Wir suchen nach der Erstellung des OPTIONS PANELs
opt_regex = re.compile(r'self\.options_header_label\.bind\("<Button-1>", lambda e: self\.toggle_panel\(\'options\'\)\)\s*self\.options_content = tk\.Frame.*?pack\(fill=tk\.X\)', re.DOTALL)
content = opt_regex.sub(lambda m: m.group(0) + logo_btn_code, content, count=1)

# 2. Methoden 'change_custom_logo', 'update_server_status', 'add_custom_server' und 'install_yaca_only' zur CacheClearerApp Klasse hinzufügen
methods_code = '''
    def change_custom_logo(self):
        from tkinter import filedialog
        import json
        file_path = filedialog.askopenfilename(title="Wähle dein Logo", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.ico")])
        if file_path:
            BRANDING['logo_path'] = file_path
            # Save config
            config_file = Path(__file__).parent / "zauberpoets_config.json"
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                cfg['branding']['logo_path'] = file_path
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(cfg, f, indent=2, ensure_ascii=False)
                
                # Update UI
                from PIL import Image, ImageTk
                img = Image.open(file_path)
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                self.logo_label.config(image=self.logo_img, text="")
                self.log("Logo erfolgreich geändert!")
            except Exception as e:
                self.log(f"Fehler beim Speichern des Logos: {e}")

    def add_custom_server(self):
        from tkinter import simpledialog
        import json
        new_server = simpledialog.askstring("Server hinzufügen", "Gib die Server IP:Port ein (z.B. 127.0.0.1:30120):")
        if new_server:
            try:
                ip, port = new_server.split(':')
                port = int(port)
                new_entry = {'name': f"Custom: {ip}", 'host': ip, 'port': port, 'info_port': port}
                SERVER_CONFIG.append(new_entry)
                
                # Update Dropdown
                self.server_combo['values'] = [s['name'] for s in SERVER_CONFIG]
                self.server_combo.set(new_entry['name'])
                self.update_server_status()
                
                # Save to config
                config_file = Path(__file__).parent / "zauberpoets_config.json"
                with open(config_file, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                cfg['servers'] = SERVER_CONFIG
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(cfg, f, indent=2, ensure_ascii=False)
                    
                self.log(f"Custom Server {ip} hinzugefügt.")
            except Exception as e:
                from tkinter import messagebox
                messagebox.showerror("Fehler", "Ungültiges Format. Bitte IP:Port verwenden.")

    def update_server_status(self):
        selected_name = self.server_combo.get()
        server = next((s for s in SERVER_CONFIG if s['name'] == selected_name), SERVER_CONFIG[0])
        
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

    def install_yaca_only(self):
        import tempfile, zipfile, urllib.request, shutil
        from tkinter import messagebox
        self.log("═══ YACA PLUGIN AUTO-INSTALLATION ═══")
        
        if not self.ts_path or not self.ts_path.exists():
            self.log("✗ TeamSpeak 3 nicht gefunden! YACA kann nicht installiert werden.")
            return False
            
        try:
            ts_folder = self.ts_path.parent
            plugins_folder = ts_folder / "plugins"
            plugins_folder.mkdir(parents=True, exist_ok=True)
            
            # YACA Github Release
            api_url = "https://api.github.com/repos/yaca-systems/yaca-voice/releases/latest"
            self.log("   Prüfe neueste YACA Version...")
            req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
            download_url = None
            
            try:
                with urllib.request.urlopen(req, timeout=5) as response:
                    import json
                    release_data = json.loads(response.read().decode())
                    for asset in release_data.get('assets', []):
                        if 'ts3_plugin' in asset['name'].lower() or 'plugin' in asset['name'].lower():
                            download_url = asset['browser_download_url']
                            break
            except Exception as api_err:
                self.log(f"API Fehler (Fallback wird genutzt): {api_err}")
                
            if not download_url:
                # Fallback to general YACA website download or manual
                self.log("⚠ Kein automatischer Downloadlink gefunden. Öffne YACA Website...")
                import webbrowser
                webbrowser.open("https://yaca.systems")
                messagebox.showinfo("YACA", "Bitte lade das Plugin manuell herunter und installiere es.")
                return False
                
            temp_dir = Path(tempfile.gettempdir())
            yaca_file = temp_dir / "yaca.ts3_plugin"
            
            # Use curl/powershell for download if urllib fails
            self.log("   Lade YACA Plugin herunter...")
            import subprocess
            subprocess.run(["powershell", "-Command", f"Invoke-WebRequest -Uri '{download_url}' -OutFile '{yaca_file}'"], check=True)
            
            # ts3_plugin files are just zip files
            self.log("   Entpacke YACA...")
            with zipfile.ZipFile(yaca_file, 'r') as zip_ref:
                zip_ref.extractall(plugins_folder)
                
            self.log("✓ YACA Plugin erfolgreich installiert!")
            try:
                yaca_file.unlink()
            except: pass
            
            messagebox.showinfo("YACA", "YACA wurde erfolgreich installiert!\\nBitte starte TeamSpeak neu.")
            return True
        except Exception as e:
            self.log(f"✗ YACA Installation Fehler: {e}")
            return False
            
    def _switch_voice_plugin(self):
        """Aktiviert/Deaktiviert TS Plugins basierend auf Launcher-Settings (YACA/SaltyChat)"""
        if not self.ts_path or not self.ts_path.exists():
            return
            
        ts_folder = self.ts_path.parent
        plugins_folder = ts_folder / "plugins"
        if not plugins_folder.exists():
            return
            
        use_yaca = getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get()
        use_salty = getattr(self, 'auto_install_saltychat_var', tk.BooleanVar(value=False)).get()
        
        # Helper zum Umbenennen
        def set_plugin_state(name_part, enable):
            for file in plugins_folder.glob(f"*{name_part}*"):
                if file.is_file():
                    path_str = str(file)
                    is_disabled = path_str.endswith(".disabled")
                    
                    if enable and is_disabled:
                        new_path = path_str[:-9] # remove .disabled
                        try:
                            file.rename(new_path)
                        except: pass
                    elif not enable and not is_disabled:
                        new_path = path_str + ".disabled"
                        try:
                            file.rename(new_path)
                        except: pass
                        
        if use_yaca:
            set_plugin_state("yaca", True)
            set_plugin_state("saltychat", False)
            self.log("YACA aktiviert, SaltyChat deaktiviert.")
        elif use_salty:
            set_plugin_state("saltychat", True)
            set_plugin_state("yaca", False)
            self.log("SaltyChat aktiviert, YACA deaktiviert.")
'''

# Finde das Ende der Klasse und füge Methoden ein (vor def main() oder if __name__ == "__main__")
content = re.sub(r'(?=\nif __name__ == "__main__":)', methods_code + "\n", content)

# 3. Den Call zu `_switch_voice_plugin()` vor dem Starten von TS3 einbauen
ts_start_code = '''
                    if self.auto_ts_var.get():
                        if not self.is_teamspeak_running():
                            self.log("═══ TEAMSPEAK START ═══")
                            self._switch_voice_plugin()  # NEU
                            self.log("TeamSpeak wird gestartet...")'''
content = content.replace('''
                    if self.auto_ts_var.get():
                        if not self.is_teamspeak_running():
                            self.log("═══ TEAMSPEAK START ═══")
                            self.log("TeamSpeak wird gestartet...")''', ts_start_code)

# 4. In start_without_cache_thread und clear_cache die Installation aufrufen
content = content.replace('''
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_saltychat_only()''', '''
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_saltychat_only()
                    
                    if getattr(self, 'auto_install_yaca_var', tk.BooleanVar(value=False)).get():
                        if ts_was_installed or (self.ts_path and self.ts_path.exists()):
                            self.install_yaca_only()''')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Advanced UI Refactoring done.")
