#!/usr/bin/env python3
"""Minimal CrimsonVeil Launcher"""
import tkinter as tk
from tkinter import messagebox
import os
import sys

# Colors
COLORS = {
    'bg_dark': '#0a0a0a',
    'bg_panel': '#1a1a1a',
    'crimson': '#8B0000',
    'crimson_bright': '#DC143C',
    'text_primary': '#FFFFFF',
    'text_secondary': '#AAAAAA',
}

class MinimalLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("CRIMSONVEIL LAUNCHER")
        self.root.geometry("600x700")
        self.root.configure(bg=COLORS['bg_dark'])
        
        # Header
        header = tk.Frame(self.root, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, pady=10)
        
        tk.Label(header, text="☽", font=('Arial', 48), 
                fg=COLORS['crimson_bright'], bg=COLORS['bg_dark']).pack()
        
        tk.Label(header, text="CRIMSONVEIL", font=('Arial', 28, 'bold'),
                fg=COLORS['crimson_bright'], bg=COLORS['bg_dark']).pack()
        
        tk.Label(header, text="LAUNCHER", font=('Arial', 12),
                fg=COLORS['text_secondary'], bg=COLORS['bg_dark']).pack()
        
        # Cache Status Panel
        panel = tk.Frame(self.root, bg=COLORS['bg_panel'], bd=1, relief=tk.SOLID)
        panel.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(panel, text="CACHE STATUS", font=('Arial', 10, 'bold'),
                fg=COLORS['crimson_bright'], bg=COLORS['bg_panel']).pack(anchor=tk.W, padx=10, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.root, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(btn_frame, text="STARTE RP!", bg=COLORS['crimson'], fg='white',
                 font=('Arial', 12, 'bold'), height=2).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        
        tk.Button(btn_frame, text="MIT CACHE", bg=COLORS['bg_panel'], fg='white',
                 font=('Arial', 12, 'bold'), height=2).pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=5)
        
        # Log
        self.log_text = tk.Text(self.root, height=10, bg='#0a0a0a', fg='#00ff00',
                               font=('Consolas', 9))
        self.log_text.pack(fill=tk.X, padx=10, pady=10)
        self.log("CrimsonVeil Launcher gestartet")
    
    def log(self, msg):
        self.log_text.insert(tk.END, f"[12:00:00] {msg}\n")
        self.log_text.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = MinimalLauncher(root)
    root.mainloop()
