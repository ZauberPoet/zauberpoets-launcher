#!/usr/bin/env python3
with open('K:\\Dundee Extern\\tools\\crimson_launcher\\crimson_launcher_v5_BACKUP.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add Kitt overlay class before CacheClearerApp
kitt_overlay = '''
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
        
    def close(self):
        self.active = False
        self.destroy()

'''

content = content.replace('class CacheClearerApp:', kitt_overlay + 'class CacheClearerApp:')

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Added Kitt overlay')
