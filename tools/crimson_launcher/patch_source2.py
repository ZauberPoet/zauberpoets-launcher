#!/usr/bin/env python3
import re

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove all the unnecessary methods
old_methods = '''    def start_drag(self, event):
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
        """Responsive Skalierung des Inhalts bei Fenstergrößenänderung"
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
    
    def center_window(self):'''

new_methods = '''    def center_window(self):'''

if old_methods in content:
    content = content.replace(old_methods, new_methods)
    print('Removed old methods')
else:
    print('Could not find old methods block')

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'w', encoding='utf-8') as f:
    f.write(content)
