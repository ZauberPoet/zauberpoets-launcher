#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tooltip - Hover tooltips for the unified launcher.

Reads its text from the shared launcher language files (langs.json
`tooltips` section) so the wording stays identical to the tkinter
variant. Falls back to a literal English/German default when the key
is missing or the launcher_core language files are unavailable.

Usage:
    from ..tooltip import ToolTip
    ToolTip(button, "start_rp")                      # key from langs.json
    ToolTip(button, "Beliebiger Text")               # literal text
"""

from pathlib import Path
import json
import sys
from PyQt6.QtCore import QObject

_LANGS_FILE = None


def _is_frozen():
    return bool(getattr(sys, "frozen", False))


def _frozen_root():
    """Directory where the onefile EXE extracted itself (or the EXE folder)."""
    return getattr(sys, "_MEIPASS", None) or Path(sys.executable).parent


def _search_roots():
    roots = []
    if _is_frozen():
        roots.append(Path(_frozen_root()))
        roots.append(Path(sys.executable).parent)
        exe_parent = Path(sys.executable).parent.parent
        roots.append(exe_parent)
    else:
        here = Path(__file__).resolve()
        roots.append(here.parent)                    # ui/
        roots.extend(here.parents)                   # unified_launcher/, crimson_launcher/, ...
    return roots


def _langs_file():
    global _LANGS_FILE
    if _LANGS_FILE is None:
        for root in _search_roots():
            candidate = Path(root) / "langs.json"
            if candidate.exists():
                _LANGS_FILE = candidate
                break
    return _LANGS_FILE


def _tooltip_text(key_or_text, default=""):
    """Resolve a tooltip: language key first, then the literal text."""
    text = default or key_or_text
    langs_path = _langs_file()
    if langs_path:
        try:
            with open(langs_path, "r", encoding="utf-8") as f:
                langs = json.load(f)
            de_tips = langs.get("de", {}).get("tooltips", {})
            en_tips = langs.get("en", {}).get("tooltips", {})
            if key_or_text in de_tips:
                return de_tips[key_or_text]
            if key_or_text in en_tips:
                return en_tips[key_or_text]
            # Also allow top-level keys (e.g. "launcher_conceal")
            if key_or_text in langs.get("de", {}):
                return langs["de"][key_or_text]
            if key_or_text in langs.get("en", {}):
                return langs["en"][key_or_text]
        except Exception:
            pass
    return text


def t_key(key, default=""):
    """Translate a UI key via launcher_core.t() with a literal fallback."""
    try:
        from launcher_core import t
        return t(key, default)
    except Exception:
        return default or key


class ToolTip(QObject):
    """Hover tooltip for any QWidget.

    Uses Qt's native tooltip system (QWidget.setToolTip). The previous version
    built its own Qt.ToolTip top-level window on every mouse enter and tore it
    down on leave, which created and destroyed a real window each time the
    pointer crossed a widget - that window flashed up for a few milliseconds
    and was very noticeable while moving the mouse around the launcher.
    """

    def __init__(self, widget, text_or_key, default=""):
        super().__init__(widget)
        self.widget = widget
        self.key = text_or_key
        self.text = _tooltip_text(text_or_key, default)
        widget.setToolTip(self.text)

    def set_text(self, text):
        """Update the tooltip text at runtime."""
        self.text = text
        self.widget.setToolTip(text)

    def set_key(self, key_or_text, default=""):
        self.key = key_or_text
        self.set_text(_tooltip_text(key_or_text, default))
