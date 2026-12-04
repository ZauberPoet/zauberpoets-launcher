# -*- coding: utf-8 -*-
"""
Unified Launcher UI Stylesheet - Mica/Acrylic simulation for Win11, Acrylic fallback for Win10.

generate_style(colors) accepts a user-editable color dict so the whole launcher
(including the K.I.T.T. scanner) can be re-themed at runtime.
"""

from .fonts import merge_fonts, resolve_family, scaled

DEFAULT_COLORS = {
    "accent": "#FF4F00",
    "accent_hover": "#FF6A2A",
    "accent_active": "#CC3B00",
    "bg": "#303030",
    "bg_panel": "#282828",
    "bg_card": "#3A3A3A",
    "border": "#444444",
    "border_hover": "#4A4A4A",
    "text": "#FFFFFF",
    "text_muted": "#AAAAAA",
    "success": "#2ecc71",
    "error": "#e74c3c",
    "warning": "#f1c40f",
    "kitt_focus": "#ff0000",
    "kitt_trail2": "#8b0000",
    "kitt_trail1": "#4a0000",
    "kitt_off": "#200000",
}

# Nice presets the user can pick from
PRESETS = {
    "Outback Orange": {},
    "Crimson": {
        "accent": "#DC143C", "accent_hover": "#EF2A50", "accent_active": "#A80E2E",
        "bg": "#1A1013", "bg_panel": "#221417", "bg_card": "#2E1A1F",
        "border": "#3D2329", "border_hover": "#4E2C34",
        "kitt_focus": "#FF2A4D", "kitt_trail2": "#A01028", "kitt_trail1": "#5A0814",
    },
    "Midnight Blue": {
        "accent": "#3B82F6", "accent_hover": "#5C9BFF", "accent_active": "#2563EB",
        "bg": "#101725", "bg_panel": "#161F33", "bg_card": "#1F2B42",
        "border": "#2A3A57", "border_hover": "#375080",
        "kitt_focus": "#4DA3FF", "kitt_trail2": "#1E5FA8", "kitt_trail1": "#0F3563",
    },
    "Toxic Green": {
        "accent": "#39FF14", "accent_hover": "#5CFF3D", "accent_active": "#2BCC0F",
        "bg": "#0E1610", "bg_panel": "#141F17", "bg_card": "#1D2C22",
        "border": "#26382C", "border_hover": "#33503C",
        "text": "#E6FFE6",
        "kitt_focus": "#39FF14", "kitt_trail2": "#1E9E0E", "kitt_trail1": "#0F5A08",
    },
    "Gold Rush": {
        "accent": "#E6A817", "accent_hover": "#F5C142", "accent_active": "#B9830F",
        "bg": "#1C1810", "bg_panel": "#241F14", "bg_card": "#332B1B",
        "border": "#413723", "border_hover": "#564A2E",
        "kitt_focus": "#FFC93C", "kitt_trail2": "#B9830F", "kitt_trail1": "#6B4F08",
    },
    "Cyber Purple": {
        "accent": "#A855F7", "accent_hover": "#BD73FF", "accent_active": "#8438D6",
        "bg": "#17101F", "bg_panel": "#1E1629", "bg_card": "#291F38",
        "border": "#342A47", "border_hover": "#453860",
        "kitt_focus": "#C77DFF", "kitt_trail2": "#8438D6", "kitt_trail1": "#4E1F85",
    },
    "Clean Light": {
        "accent": "#E8590C", "accent_hover": "#F47333", "accent_active": "#C14808",
        "bg": "#F5F5F5", "bg_panel": "#EBEBEB", "bg_card": "#FFFFFF",
        "border": "#C8C8C8", "border_hover": "#A8A8A8",
        "text": "#1A1A1A", "text_muted": "#5A5A5A",
        "kitt_focus": "#FF2222", "kitt_trail2": "#B01818", "kitt_trail1": "#601010",
    },
    "Monochrome": {
        "accent": "#FFFFFF", "accent_hover": "#E0E0E0", "accent_active": "#BDBDBD",
        "bg": "#1C1C1C", "bg_panel": "#242424", "bg_card": "#2E2E2E",
        "border": "#3A3A3A", "border_hover": "#4A4A4A", "text_muted": "#9A9A9A",
        "kitt_focus": "#FFFFFF", "kitt_trail2": "#9A9A9A", "kitt_trail1": "#5A5A5A",
        "kitt_off": "#2A2A2A",
    },
}

# Readable stylesheet keys for the settings UI
COLOR_LABELS = {
    "accent": "Akzent (Buttons, Auswahl)",
    "accent_hover": "Akzent Hover",
    "accent_active": "Akzent Gedrückt",
    "bg": "Fenster-Hintergrund",
    "bg_panel": "Panel-Hintergrund",
    "bg_card": "Karten / Eingaben",
    "border": "Rahmen",
    "border_hover": "Rahmen Hover",
    "text": "Text",
    "text_muted": "Sekundärtext",
    "success": "Erfolg (Grün)",
    "error": "Fehler (Rot)",
    "warning": "Warnung (Gelb)",
    "kitt_focus": "K.I.T.T. Fokus",
    "kitt_trail2": "K.I.T.T. Schweif hell",
    "kitt_trail1": "K.I.T.T. Schweif dunkel",
    "kitt_off": "K.I.T.T. Aus",
}

STATE_COLORS = ("accent", "accent_hover", "accent_active", "bg", "bg_panel",
                "bg_card", "border", "border_hover", "text", "text_muted",
                "success", "error", "warning")


def merge_colors(colors=None):
    """Merge a partial user dict over the defaults."""
    merged = dict(DEFAULT_COLORS)
    if colors:
        merged.update({k: v for k, v in colors.items() if k in merged and v})
    return merged


# Config key holding the user's palette
COLOR_CONFIG_KEY = "ui_colors"
FONT_CONFIG_KEY = "ui_fonts"


def load_colors(config=None):
    """Load the merged palette (defaults <- user config)."""
    if config is None:
        try:
            from launcher_core import load_config as _load_config
            config = _load_config()
        except Exception:
            config = {}
    stored = config.get(COLOR_CONFIG_KEY) or {}
    return merge_colors(stored)


def load_fonts(config=None):
    """Load the merged typography (defaults <- user config)."""
    if config is None:
        try:
            from launcher_core import load_config as _load_config
            config = _load_config()
        except Exception:
            config = {}
    return merge_fonts(config.get(FONT_CONFIG_KEY) or {})


def save_fonts(fonts, config=None):
    try:
        from launcher_core import load_config as _load_config, save_config as _save_config
    except Exception:
        return merge_fonts(fonts)
    if config is None:
        config = _load_config()
    merged = merge_fonts(fonts)
    config[FONT_CONFIG_KEY] = merged
    _save_config(config)
    return merged


def save_colors(colors, config=None):
    """Persist only the non-default values so configs stay small."""
    try:
        from launcher_core import load_config as _load_config, save_config as _save_config
    except Exception:
        return merge_colors(colors)
    if config is None:
        config = _load_config()
    merged = merge_colors(colors)
    config[COLOR_CONFIG_KEY] = merged
    _save_config(config)
    return merged


def _style(c, font=None):
    accent = c["accent"]
    accent_hover = c["accent_hover"]
    accent_active = c["accent_active"]
    fam = resolve_family((font or {}).get("family", "Segoe UI"))
    f = scaled(font)
    return f"""
QMainWindow {{
    background-color: {c['bg']};
}}
QWidget {{
    background-color: {c['bg']};
    color: {c['text']};
    font-family: "{fam}", "Segoe UI", Arial, sans-serif;
    font-size: {f(13)}px;
}}
QFrame#sidebar {{
    background-color: {c['bg_panel']};
    border-right: 1px solid {c['border']};
}}
QFrame#contentFrame {{
    background-color: {c['bg']};
}}

/* ---- Navigation buttons ---- */
QPushButton#navButton {{
    background-color: transparent;
    color: {c['text_muted']};
    border: none;
    border-radius: 6px;
    text-align: left;
    padding: 12px 20px;
    margin: 2px 10px;
    font-size: {f(14)}px;
    font-weight: 500;
}}
QPushButton#navButton:hover {{
    background-color: {c['bg_card']};
    color: {c['text']};
}}
QPushButton#navButton:checked {{
    background-color: {accent};
    color: #FFFFFF;
}}

/* ---- Buttons ---- */
QPushButton {{
    background-color: {c['bg_card']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 6px;
    padding: 8px 18px;
    font-size: {f(13)}px;
}}
QPushButton:hover {{
    background-color: {c['border_hover']};
    border-color: {accent};
}}
QPushButton:pressed {{
    background-color: {accent};
    color: {c['text']};
}}
QPushButton:disabled {{
    background-color: {c['bg']};
    color: {c['text_muted']};
}}
QPushButton#primaryBtn {{
    background-color: {accent};
    color: {c['text']};
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
    font-weight: bold;
}}
QPushButton#primaryBtn:hover {{
    background-color: {c['accent_hover']};
}}
QPushButton#primaryBtn:pressed {{
    background-color: {c['accent_active']};
}}

/* ---- Section cards (original launcher's stacked panels) ---- */
QFrame#sectionCard {{
    background-color: {c['bg_panel']};
    border: 1px solid {c['border']};
    border-radius: 10px;
}}QFrame#sectionHeader {{
    background-color: {c['bg_card']};
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    border-bottom: 1px solid {c['border']};
}}
QLabel#sectionTitle {{
    font-size: {f(14)}px;
    font-weight: bold;
    color: {accent};
}}
QFrame#sectionHeader {{
    background-color: {c['bg_card']};
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    border-bottom: 1px solid {c['border']};
}}
QFrame#sectionHeader:hover {{
    background-color: {c['border_hover']};
}}
QPushButton#sectionToggle {{
    background-color: transparent;
    color: {c['text']};
    border: none;
    font-size: {f(14)}px;
    font-weight: bold;
    padding: 0px;
}}
QPushButton#sectionToggle:hover {{
    color: {accent};
}}
QPushButton#sectionToggle {{
    background-color: transparent;
    color: {c['text_muted']};
    border: none;
    font-size: {f(11)}px;
}}
QPushButton#sectionToggle:hover {{
    color: {accent};
}}
QFrame#sectionBody {{
    background-color: transparent;
    border-bottom-left-radius: 10px;
    border-bottom-right-radius: 10px;
}}

/* ---- App header ---- */
QFrame#header {{
    background-color: {c['bg_panel']};
    border-bottom: 1px solid {c['border']};
}}

QLabel#kittQuote {{
    color: {c['text_muted']};
    background: transparent;
    font-style: italic;
}}

/* ---- Branding (custom title + logo above the K.I.T.T. light) ---- */
QLabel#brandTitle {{
    font-size: {f(24)}px;
    font-weight: bold;
    color: {accent};
    background: transparent;
}}
QLabel#brandLogo {{
    background: transparent;
}}

/* ---- Version buttons keep their semantic colors ---- */
QPushButton#modeBtn:checked {{
    background-color: {accent};
    color: {c['text']};
    border: 2px solid {accent};
}}
QPushButton#modeBtn {{
    color: {c['text_muted']};
}}
QPushButton#versionBtn {{
    padding: 8px 14px;
}}
QPushButton#versionBtn:checked {{
    color: {c['text']};
}}

/* ---- Conceal button ---- */
QPushButton#concealBtn {{
    background-color: #8b0000;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}}
QPushButton#concealBtn:hover {{
    background-color: #a30000;
}}

/* ---- Input fields ---- */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {{
    background-color: {c['bg_card']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 4px;
    padding: 6px 10px;
    min-height: 20px;
    selection-background-color: {accent};
    selection-color: {c['text']};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 1px solid {accent};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {c['bg_card']};
    color: {c['text']};
    selection-background-color: {accent};
    border: 1px solid {c['border']};
}}

/* ---- Checkboxes / Radio ---- */
QCheckBox, QRadioButton {{
    color: {c['text']};
    spacing: 8px;
    padding: 4px;
    background: transparent;
}}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 18px;
    height: 18px;
    border: 1px solid {c['border_hover']};
    background-color: {c['bg_card']};
    border-radius: 3px;
}}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background-color: #E8E8E8;
    border-color: #E8E8E8;
}}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
    border-color: {accent};
}}
QRadioButton::indicator {{
    border-radius: 9px;
}}
QRadioButton::indicator:checked {{
    background-color: {accent};
    border-color: {accent};
}}

/* ---- Group boxes ---- */
QGroupBox {{
    background-color: {c['bg_panel']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    margin-top: 14px;
    padding: 16px 12px 12px 12px;
    font-weight: bold;
    color: {c['text']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 2px 8px;
    color: {accent};
}}

/* ---- Tables ---- */
QTableWidget, QTreeView {{
    background-color: {c['bg']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 6px;
    gridline-color: {c['border']};
    alternate-background-color: {c['bg_panel']};
}}
QTableWidget::item:selected, QTreeView::item:selected {{
    background-color: {accent};
    color: {c['text']};
}}
QHeaderView::section {{
    background-color: {c['bg_panel']};
    color: {c['text']};
    border: 1px solid {c['border']};
    padding: 8px;
    font-weight: bold;
}}

/* ---- Tabs ---- */
QTabWidget::pane {{
    border: 1px solid {c['border']};
    background-color: {c['bg_panel']};
    border-radius: 6px;
    top: -1px;
}}
QTabBar::tab {{
    background-color: {c['bg']};
    color: {c['text_muted']};
    border: 1px solid {c['border']};
    border-bottom: none;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}}
QTabBar::tab:selected {{
    background-color: {c['bg_panel']};
    color: {accent};
    font-weight: bold;
}}
QTabBar::tab:hover:!selected {{
    background-color: {c['bg_card']};
    color: {c['text']};
}}

/* ---- Scrollbars ---- */
QScrollBar:vertical {{
    background-color: {c['bg']};
    width: 12px;
    border-radius: 6px;
}}
QScrollBar::handle:vertical {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop-color: {accent}, stop-color: {accent_active});
    border-radius: 6px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop-color: {accent_hover}, stop-color: {accent});
}}
QScrollBar:horizontal {{
    background-color: {c['bg']};
    height: 12px;
    border-radius: 6px;
}}
QScrollBar::handle:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop-color: {accent}, stop-color: {accent_active});
    border-radius: 6px;
    min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop-color: {accent_hover}, stop-color: {accent});
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    height: 0;
    width: 0;
}}
QScrollArea {{
    border: none;
    background: transparent;
}}

/* ---- Labels ---- */
QLabel {{
    color: {c['text']};
    background: transparent;
}}
QLabel#titleLabel {{
    font-size: {f(22)}px;
    font-weight: bold;
    color: {c['text']};
}}
QLabel#subtitleLabel {{
    font-size: {f(13)}px;
    color: {c['text_muted']};
}}

/* ---- Status bar ---- */
QStatusBar {{
    background-color: {c['bg_panel']};
    color: {c['text_muted']};
    border-top: 1px solid {c['border']};
}}
QStatusBar::item {{
    border: none;
}}

/* ---- Dialogs ---- */
QMessageBox {{
    background-color: {c['bg']};
    color: {c['text']};
}}
QDialog {{
    background-color: {c['bg']};
    color: {c['text']};
}}
QToolTip {{
    background-color: {c['bg_card']};
    color: {c['text']};
    border: 1px solid {c['border']};
    padding: 6px;
}}
"""


def generate_style(colors=None, font=None):
    """Generate the QSS stylesheet.

    colors re-themes everything, ont sets the family/size scale.
    """
    return _style(merge_colors(colors), merge_fonts(font))
