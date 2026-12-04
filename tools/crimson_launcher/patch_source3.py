#!/usr/bin/env python3
import re

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and remove lines containing start_drag, on_drag, add_resize_grip, start_resize, on_resize, stop_resize, _reposition_resize_handles, toggle_maximize, start_scroll_drag, on_scroll_drag, minimize_window
# We'll remove from start_drag to the end of minimize_window

new_lines = []
skip = False
skip_end = None

i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if we're at the start of a method to remove
    if '    def start_drag(self, event):' in line:
        skip = True
        skip_end = None
        i += 1
        continue
    
    if skip and '    def center_window(self):' in line:
        skip = False
        skip_end = None
        new_lines.append(line)
        i += 1
        continue
    
    if skip:
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

with open('K:\\Dundee Extern\\tools\\crimson_launcher\\micks_magic_launcher.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Done')
