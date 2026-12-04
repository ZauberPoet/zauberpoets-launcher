#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Settings Panel - Launcher settings (full feature parity with tkinter variant)
Autostart, auto-install, language and a full color customization tab.
"""

import os
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLabel, QPushButton, QFrame, QLineEdit,
                             QComboBox, QCheckBox, QGroupBox, QTabWidget,
                             QMessageBox, QColorDialog, QScrollArea,
                             QListWidget, QRadioButton, QDoubleSpinBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from ..tooltip import ToolTip
from ..style import merge_colors, save_colors, COLOR_LABELS, DEFAULT_COLORS, PRESETS
from ..widgets.voice_map_dialog import VoiceMapDialog
from launcher_core import (load_config, save_config, find_redm, find_fivem,
                           find_teamspeak, GAME_MODE_REDM, GAME_MODE_FIVEM,
                           refresh_voice_plugin_map_data, apply_voice_plugin_choice,
                           normalize_mapping_entry)

try:
    from .setup_wizard import SetupWizard
except Exception:
    SetupWizard = None

LANGUAGES = ["de", "en", "es", "fr", "it", "pt", "pl"]
LANGUAGE_NAMES = {
    "de": "Deutsch", "en": "English", "es": "Español", "fr": "Français",
    "it": "Italiano", "pt": "Português", "pl": "Polski",
}


class ColorRow(QWidget):
    """A row with a label, a swatch button and a hex field."""
    color_changed = pyqtSignal(str)

    def __init__(self, key, label, value):
        super().__init__()
        self.key = key
        self.value = value

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.name_label = QLabel(label)
        self.name_label.setMinimumWidth(180)
        layout.addWidget(self.name_label)

        self.swatch = QPushButton()
        self.swatch.setFixedSize(40, 26)
        self.swatch.setCursor(Qt.CursorShape.PointingHandCursor)
        self.swatch.clicked.connect(self.pick_color)
        layout.addWidget(self.swatch)

        self.hex_input = QLineEdit(value)
        self.hex_input.setMaximumWidth(110)
        self.hex_input.textChanged.connect(self.on_hex_changed)
        layout.addWidget(self.hex_input)

        layout.addStretch()
        self.update_swatch(value)

    def update_swatch(self, value):
        self.value = value
        self.swatch.setStyleSheet(
            f"background-color: {value}; border: 1px solid {DEFAULT_COLORS['border']}; border-radius: 4px;")
        if self.hex_input.text() != value:
            self.hex_input.blockSignals(True)
            self.hex_input.setText(value)
            self.hex_input.blockSignals(False)

    def pick_color(self):
        color = QColorDialog.getColor(QColor(self.value), self, f"Farbe wählen: {self.key}")
        if color.isValid():
            self.update_swatch(color.name())
            self.color_changed.emit(color.name())

    def on_hex_changed(self, text):
        text = text.strip()
        if QColor(text).isValid():
            self.value = text
            self.swatch.setStyleSheet(
                f"background-color: {text}; border: 1px solid {DEFAULT_COLORS['border']}; border-radius: 4px;")
            self.color_changed.emit(text)

    def set_value(self, value):
        self.update_swatch(value)

    def retranslate(self):
        pass


class SettingsPanel(QWidget):
    colors_changed = pyqtSignal(dict)
    language_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.config = load_config()
        from ..style import load_fonts
        self.fonts = load_fonts(self.config)
        self._loading_fonts = True
        self.current_colors = merge_colors(self.config.get("ui_colors"))
        self.voice_plugin_map = self.config.get('voice_plugin_map') or {}
        if not isinstance(self.voice_plugin_map, dict):
            self.voice_plugin_map = {}
        self.active_plugin = self.voice_plugin_map.get('active', 'none')
        self._brand_title = self.config.get('branding_title', 'ZAUBERPOETS LAUNCHER')
        self._brand_logo = self.config.get('branding_logo', '')
        self._brand_show_logo = self.config.get('branding_show_logo', True)
        self.setup_ui()
        self.load_settings()
        self.retranslate()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)


        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self._setup_general_tab()
        self._setup_autostart_tab()
        self._setup_install_tab()
        self._setup_voice_tab()
        self._setup_branding_tab()
        self._setup_fonts_tab()
        self._setup_colors_tab()
        self._setup_advanced_tab()

        # Save / Reset
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.reset_btn = QPushButton("Zurücksetzen")
        self.reset_btn.setMinimumHeight(40)
        self.reset_btn.clicked.connect(self.load_settings)
        layout.addWidget(self.reset_btn)

        self.wizard_btn = QPushButton("⚙️ Einrichtungs-Assistent")
        self.wizard_btn.setMinimumHeight(40)
        self.wizard_btn.clicked.connect(self.run_setup_wizard)
        layout.addWidget(self.wizard_btn)

        self.save_btn = QPushButton("Einstellungen speichern")
        self.save_btn.setObjectName("primaryBtn")
        self.save_btn.setMinimumHeight(40)
        self.save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)

    # ---------------- Tabs ----------------
    def _setup_general_tab(self):
        self.general_tab = QWidget()
        gl = QVBoxLayout(self.general_tab)

        self.paths_group = QGroupBox("Game Pfade")
        pl = QFormLayout(self.paths_group)

        self.redm_path = QLineEdit()
        found_redm = find_redm()
        if found_redm:
            self.redm_path.setText(str(found_redm))
        self.redm_label = QLabel("RedM:")
        pl.addRow(self.redm_label, self.redm_path)

        self.fivem_path = QLineEdit()
        found_fivem = find_fivem()
        if found_fivem:
            self.fivem_path.setText(str(found_fivem))
        self.fivem_label = QLabel("FiveM:")
        pl.addRow(self.fivem_label, self.fivem_path)

        self.ts_path = QLineEdit()
        found_ts = find_teamspeak()
        if found_ts:
            self.ts_path.setText(str(found_ts))
        self.ts_label = QLabel("TeamSpeak:")
        pl.addRow(self.ts_label, self.ts_path)

        gl.addWidget(self.paths_group)


        self.lang_group = QGroupBox("Sprache")
        ll = QHBoxLayout(self.lang_group)
        self.lang_combo = QComboBox()
        for lang in LANGUAGES:
            self.lang_combo.addItem(LANGUAGE_NAMES.get(lang, lang), lang)
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        ToolTip(self.lang_combo, "language", "Sprache des Launchers ändern")
        ll.addWidget(self.lang_combo)
        ll.addStretch()
        gl.addWidget(self.lang_group)

        self.sync_group = QGroupBox("Sync")
        sync_layout = QVBoxLayout(self.sync_group)
        self.sync_checkbox = QCheckBox("Sync aktiviert")
        self.sync_checkbox.toggled.connect(self.on_sync_toggled)
        ToolTip(self.sync_checkbox, "sync", "Sync aktivieren oder deaktivieren")
        sync_layout.addWidget(self.sync_checkbox)
        self.sync_label = QLabel("")
        self.sync_label.setObjectName("subtitleLabel")
        sync_layout.addWidget(self.sync_label)
        gl.addWidget(self.sync_group)

        gl.addStretch()
        self.general_tab_index = self.tabs.addTab(self.general_tab, "Allgemein")

    def _setup_autostart_tab(self):
        self.autostart_tab = QWidget()
        al = QVBoxLayout(self.autostart_tab)

        self.autostart_group = QGroupBox("Autostart Aktionen")
        asl = QVBoxLayout(self.autostart_group)

        self.auto_chks = {}
        auto_options = [
            ("leben_am_limit", "Leben am Limit (Fullscreen)", "leben_am_limit"),
            ("auto_minimize", "Launcher nach Start minimieren", "auto_minimize"),
            ("auto_steam", "Steam automatisch starten", "steam_autostart"),
            ("auto_connect", "Direkt verbinden", "connect_now"),
            ("auto_ts", "TeamSpeak automatisch starten", "ts_autostart"),
            ("auto_ts_connect", "TS automatisch mit Server verbinden", "ts_connect"),
        ]
        for key, label, tip in auto_options:
            chk = QCheckBox(label)
            chk.toggled.connect(lambda val, k=key: self._save_toggle(k, val))
            ToolTip(chk, tip)
            asl.addWidget(chk)
            self.auto_chks[key] = chk

        al.addWidget(self.autostart_group)
        al.addStretch()
        self.autostart_tab_index = self.tabs.addTab(self.autostart_tab, "Autostart")

    def _setup_install_tab(self):
        self.install_tab = QWidget()
        il = QVBoxLayout(self.install_tab)

        self.install_group = QGroupBox("Automatische Installation")
        instl = QVBoxLayout(self.install_group)

        self.install_chks = {}
        install_options = [
            ("auto_install_redm", "RedM automatisch installieren", "install_redm"),
            ("auto_install_fivem", "FiveM automatisch installieren", "install_redm"),
            ("auto_install_ts", "TeamSpeak automatisch installieren", "install_teamspeak"),
            ("auto_install_saltychat", "SaltyChat automatisch installieren", "install_saltychat"),
            ("auto_install_yaca", "YaCA automatisch installieren", "install_yaca"),
            ("auto_install_mumble", "Mumble automatisch installieren (FiveM)", "install_teamspeak"),
        ]
        for key, label, tip in install_options:
            chk = QCheckBox(label)
            chk.toggled.connect(lambda val, k=key: self._save_toggle(k, val))
            ToolTip(chk, tip)
            instl.addWidget(chk)
            self.install_chks[key] = chk

        il.addWidget(self.install_group)
        il.addStretch()
        self.install_tab_index = self.tabs.addTab(self.install_tab, "Installation")

    def _setup_voice_tab(self):
        """Voice plugin choice + server -> plugin mapping (both automated)."""
        self.voice_tab = QWidget()
        vl = QVBoxLayout(self.voice_tab)

        # ---- active plugin ----
        self.plugin_group = QGroupBox("Aktives Voice Plugin")
        pg = QHBoxLayout(self.plugin_group)
        self.plugin_radios = {}
        for plugin, label in (("none", "Keins"), ("saltychat", "SaltyChat"), ("yaca", "YaCA")):
            rb = QRadioButton(label)
            rb.setChecked(self.active_plugin == plugin)
            rb.toggled.connect(lambda checked, p=plugin: self.on_plugin_changed(p, checked))
            self.plugin_radios[plugin] = rb
            pg.addWidget(rb)
        pg.addStretch()
        vl.addWidget(self.plugin_group)

        # ---- server -> plugin mapping ----
        self.map_group = QGroupBox("Server zu Voice Plugin")
        mg = QVBoxLayout(self.map_group)

        self.map_list = QListWidget()
        self.map_list.setMinimumHeight(140)
        self.map_list.setAlternatingRowColors(True)
        mg.addWidget(self.map_list)

        row = QHBoxLayout()
        self.map_add_btn = QPushButton("+ Hinzufügen")
        self.map_add_btn.clicked.connect(self.add_mapping)
        row.addWidget(self.map_add_btn)

        self.map_edit_btn = QPushButton("Bearbeiten")
        self.map_edit_btn.clicked.connect(self.edit_mapping)
        row.addWidget(self.map_edit_btn)

        self.map_remove_btn = QPushButton("Entfernen")
        self.map_remove_btn.clicked.connect(self.remove_mapping)
        row.addWidget(self.map_remove_btn)

        row.addStretch()

        self.map_refresh_btn = QPushButton("Aktualisieren")
        self.map_refresh_btn.clicked.connect(self.refresh_map_list)
        row.addWidget(self.map_refresh_btn)

        mg.addLayout(row)

        hint = QLabel("Beim Verbinden wird das passende Plugin automatisch gewaehlt.")
        hint.setObjectName("subtitleLabel")
        hint.setWordWrap(True)
        mg.addWidget(hint)

        vl.addWidget(self.map_group)
        vl.addStretch()

        self.refresh_map_list()
        self.voice_tab_index = self.tabs.addTab(self.voice_tab, "Voice")

    def _setup_branding_tab(self):
        """Custom title + logo (full user freedom for the look)."""
        self.branding_tab = QWidget()
        bl = QVBoxLayout(self.branding_tab)

        self.brand_title_group = QGroupBox("Titel ueber dem Lauflicht")
        tl = QVBoxLayout(self.brand_title_group)
        self.brand_title_input = QLineEdit()
        self.brand_title_input.setMinimumHeight(36)
        self.brand_title_input.setPlaceholderText("ZAUBERPOETS LAUNCHER")
        self.brand_title_input.textChanged.connect(self._on_brand_title_changed)
        ToolTip(self.brand_title_input, "Titel ueber dem K.I.T.T. Lauflicht")
        tl.addWidget(self.brand_title_input)
        bl.addWidget(self.brand_title_group)

        self.brand_logo_group = QGroupBox("Logo unter dem Titel")
        ll = QVBoxLayout(self.brand_logo_group)

        row = QHBoxLayout()
        self.logo_path_label = QLabel("kein Logo")
        self.logo_path_label.setObjectName("subtitleLabel")
        row.addWidget(self.logo_path_label, stretch=1)

        self.logo_choose_btn = QPushButton("Logo waehlen")
        self.logo_choose_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logo_choose_btn.clicked.connect(self.choose_logo)
        row.addWidget(self.logo_choose_btn)

        self.logo_clear_btn = QPushButton("Entfernen")
        self.logo_clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logo_clear_btn.clicked.connect(self.clear_logo)
        row.addWidget(self.logo_clear_btn)
        ll.addLayout(row)

        self.logo_show_chk = QCheckBox("Logo anzeigen")
        self.logo_show_chk.toggled.connect(self._on_logo_show_changed)
        ll.addWidget(self.logo_show_chk)

        # ---- application icon (taskbar / tray / desktop) ----
        icon_row = QHBoxLayout()
        self.icon_label = QLabel("Standard-Symbol")
        self.icon_label.setObjectName("subtitleLabel")
        icon_row.addWidget(self.icon_label, stretch=1)

        self.icon_choose_btn = QPushButton("Symbol waehlen")
        self.icon_choose_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.icon_choose_btn.clicked.connect(self.choose_app_icon)
        ToolTip(self.icon_choose_btn, "Icon fuer Taskleiste, Tray und Desktop")
        icon_row.addWidget(self.icon_choose_btn)

        self.icon_reset_btn = QPushButton("Standard")
        self.icon_reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.icon_reset_btn.clicked.connect(self.reset_app_icon)
        icon_row.addWidget(self.icon_reset_btn)

        self.shortcut_btn = QPushButton("Desktop-Verknuepfung")
        self.shortcut_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.shortcut_btn.clicked.connect(self.create_shortcut)
        ToolTip(self.shortcut_btn, "Verknuepfung mit aktuellem Symbol auf dem Desktop anlegen")
        icon_row.addWidget(self.shortcut_btn)

        ll.addLayout(icon_row)

        self.icon_hint = QLabel("Symbol gilt fuer Fenster, Taskleiste, Tray und Desktop-Verknuepfung.")
        self.icon_hint.setObjectName("subtitleLabel")
        self.icon_hint.setWordWrap(True)
        ll.addWidget(self.icon_hint)

        hint = QLabel("PNG, JPG, BMP, GIF oder ICO. Wird sofort uebernommen.")
        hint.setObjectName("subtitleLabel")
        hint.setWordWrap(True)
        ll.addWidget(hint)

        bl.addWidget(self.brand_logo_group)
        bl.addStretch()

        self.branding_tab_index = self.tabs.addTab(self.branding_tab, "Logo & Titel")

    # ---------- branding slots ----------
    def _on_brand_title_changed(self, text):
        self._brand_title = text.strip()

    def _on_logo_show_changed(self, checked):
        self._brand_show_logo = bool(checked)

    def choose_logo(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Logo waehlen", "",
            "Bilder (*.png *.jpg *.jpeg *.bmp *.gif *.ico)")
        if not path:
            return
        self._brand_logo = path
        self.logo_path_label.setText(Path(path).name)
        self.logo_show_chk.setChecked(True)
        self._apply_branding()

    def clear_logo(self):
        self._brand_logo = ""
        self.logo_path_label.setText("kein Logo")
        self._apply_branding()

    def choose_app_icon(self):
        w = self._main_window()
        if w is None:
            return
        path = w.choose_icon()
        if path:
            self.icon_label.setText(Path(path).name)

    def reset_app_icon(self):
        w = self._main_window()
        if w is None:
            return
        w.reset_icon()
        self.icon_label.setText("Standard-Symbol")

    def create_shortcut(self):
        """Write the desktop shortcut with the currently selected icon."""
        import subprocess, sys, tempfile, os
        w = self._main_window()
        icon = None
        if w is not None:
            icon = w.config.get("icon_path")
            if not (icon and os.path.exists(icon)):
                icon = None
        script = os.path.join(tempfile.gettempdir(), "zauberpoets_shortcut.py")
        try:
            Path(script).write_text("""from pathlib import Path
import sys
sys.path.insert(0, r'J:\\Dundee Extern\\tools\\crimson_launcher\\unified_launcher')
from ui.shortcuts import create_shortcut
exe = sys.argv[1]
icon = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
for m in create_shortcut(exe, icon):
    print(m)
""", encoding='utf-8')
            args = [sys.executable, script, sys.executable]
            if icon:
                args.append(icon)
            subprocess.Popen(args, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            self.shortcut_btn.setText("erstellt")
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.shortcut_btn.setText("Desktop-Verknuepfung"))
        except Exception:
            self.shortcut_btn.setText("fehlgeschlagen")
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.shortcut_btn.setText("Desktop-Verknuepfung"))

    def _main_window(self):
        w = self.window()
        while w is not None and not hasattr(w, "choose_icon"):
            w = w.parent()
        return w

    def _apply_branding(self):
        """Push title/logo to the main window immediately."""
        w = self.window()
        while w is not None and not hasattr(w, "apply_branding"):
            w = w.parent()
        if w is None:
            return
        w.apply_branding(title=self._brand_title,
                         logo_path=self._brand_logo,
                         show_logo=self._brand_show_logo)

    def _setup_fonts_tab(self):
        """Typography: family, size scale, presets, glow - optionally per mode."""
        from ..fonts import PRESETS, default_fonts
        self.fonts = default_fonts()

        self.font_tab = QWidget()
        fl = QVBoxLayout(self.font_tab)

        # ---- presets ----
        self.preset_font_group = QGroupBox("Voreinstellungen")
        pg = QHBoxLayout(self.preset_font_group)
        self.font_preset_combo = QComboBox()
        for name in PRESETS.keys():
            self.font_preset_combo.addItem(name)
        self.font_preset_combo.setMinimumWidth(220)
        self.font_preset_combo.currentIndexChanged.connect(self._apply_font_preset)
        ToolTip(self.font_preset_combo, "Fertige Schriftschnitte")
        pg.addWidget(self.font_preset_combo)
        pg.addStretch()
        fl.addWidget(self.preset_font_group)

        # ---- base settings ----
        self.font_base_group = QGroupBox("Schrift")
        bl = QFormLayout(self.font_base_group)

        self.font_family_combo = QComboBox()
        from ..fonts import available_families
        self._font_families = available_families()
        self.font_family_combo.addItems(self._font_families)
        self.font_family_combo.currentIndexChanged.connect(self._on_font_changed)
        ToolTip(self.font_family_combo, "Schriftart der Oberflaeche")
        bl.addRow("Schriftart:", self.font_family_combo)

        self.font_scale_spin = QDoubleSpinBox()
        self.font_scale_spin.setRange(0.7, 2.0)
        self.font_scale_spin.setSingleStep(0.05)
        self.font_scale_spin.setSuffix(" x")
        self.font_scale_spin.valueChanged.connect(self._on_font_changed)
        ToolTip(self.font_scale_spin, "Skalierung aller Schriftgroessen")
        bl.addRow("Groesse:", self.font_scale_spin)

        self.font_bold_chk = QCheckBox("Titel fett")
        self.font_bold_chk.toggled.connect(self._on_font_changed)
        bl.addRow("", self.font_bold_chk)

        self.font_glow_chk = QCheckBox("Leuchten (Glow)")
        self.font_glow_chk.toggled.connect(self._on_font_changed)
        ToolTip(self.font_glow_chk, "Titel bekommt einen leuchtenden Schatten")
        bl.addRow("", self.font_glow_chk)

        fl.addWidget(self.font_base_group)

        # ---- per mode ----
        self.font_mode_group = QGroupBox("Pro Spielmodus")
        ml = QVBoxLayout(self.font_mode_group)

        self.font_per_mode_chk = QCheckBox("RedM und FiveM verwenden verschiedene Schriften")
        self.font_per_mode_chk.toggled.connect(self._on_font_changed)
        ToolTip(self.font_per_mode_chk, "Beim Moduswechsel die Schrift wechseln")
        ml.addWidget(self.font_per_mode_chk)

        hint = QLabel("RedM: Westernton. FiveM: modern. Beide einzeln einstellbar.")
        hint.setObjectName("subtitleLabel")
        hint.setWordWrap(True)
        ml.addWidget(hint)

        self.redm_font_combo = QComboBox()
        self.redm_font_combo.addItems(self._font_families)
        self.redm_font_combo.currentIndexChanged.connect(self._on_font_changed)
        ToolTip(self.redm_font_combo, "Schrift fuer den RedM-Modus")
        ml.addWidget(QLabel("RedM Schrift:"))
        ml.addWidget(self.redm_font_combo)

        self.fivem_font_combo = QComboBox()
        self.fivem_font_combo.addItems(self._font_families)
        self.fivem_font_combo.currentIndexChanged.connect(self._on_font_changed)
        ToolTip(self.fivem_font_combo, "Schrift fuer den FiveM-Modus")
        ml.addWidget(QLabel("FiveM Schrift:"))
        ml.addWidget(self.fivem_font_combo)

        fl.addWidget(self.font_mode_group)
        fl.addStretch()

        self.font_tab_index = self.tabs.addTab(self.font_tab, "Schriften")

    # ---------- font slots ----------
    def _apply_font_preset(self, index):
        from ..fonts import PRESETS
        name = self.font_preset_combo.currentText()
        preset = PRESETS.get(name)
        if not preset:
            return
        merged = {
            "family": preset.get("family", self.fonts.get("family")),
            "scale": preset.get("scale", 1.0),
            "bold_title": preset.get("bold_title", True),
            "glow": preset.get("glow", False),
        }
        self.fonts.update(merged)
        self._push_fonts()
        self._refresh_font_widgets()

    def _on_font_changed(self, *_a):
        if getattr(self, "_loading_fonts", False):
            return
        self.fonts["family"] = self.font_family_combo.currentText()
        self.fonts["scale"] = float(self.font_scale_spin.value())
        self.fonts["bold_title"] = self.font_bold_chk.isChecked()
        self.fonts["glow"] = self.font_glow_chk.isChecked()
        self.fonts["per_mode"] = self.font_per_mode_chk.isChecked()
        self.fonts["redm"] = {
            "family": self.redm_font_combo.currentText(),
            "scale": self.fonts["scale"],
            "bold_title": self.fonts["bold_title"],
            "glow": self.fonts["glow"],
        }
        self.fonts["fivem"] = {
            "family": self.fivem_font_combo.currentText(),
            "scale": self.fonts["scale"],
            "bold_title": self.fonts["bold_title"],
            "glow": self.fonts["glow"],
        }
        self._push_fonts()

    def _push_fonts(self):
        from ..style import save_fonts
        merged = save_fonts(self.fonts, self.config)
        w = self.window()
        while w is not None and not hasattr(w, "apply_fonts"):
            w = w.parent()
        if w is not None:
            w.apply_fonts(merged)

    def _refresh_font_widgets(self):
        self._loading_fonts = True
        try:
            fams = getattr(self, "_font_families", [])
            def set_combo(combo, family):
                if family in fams:
                    combo.setCurrentText(family)
            set_combo(self.font_family_combo, self.fonts.get("family", ""))
            set_combo(self.redm_font_combo, (self.fonts.get("redm") or {}).get("family", ""))
            set_combo(self.fivem_font_combo, (self.fonts.get("fivem") or {}).get("family", ""))
            self.font_scale_spin.setValue(float(self.fonts.get("scale", 1.0)))
            self.font_bold_chk.setChecked(bool(self.fonts.get("bold_title", True)))
            self.font_glow_chk.setChecked(bool(self.fonts.get("glow", False)))
            self.font_per_mode_chk.setChecked(bool(self.fonts.get("per_mode", False)))
        finally:
            self._loading_fonts = False

    def _setup_colors_tab(self):
        self.colors_tab = QWidget()
        cl = QVBoxLayout(self.colors_tab)

        # Presets
        self.preset_group = QGroupBox("Voreinstellungen")
        preset_layout = QHBoxLayout(self.preset_group)

        self.preset_label = QLabel("Profil:")
        preset_layout.addWidget(self.preset_label)

        self.preset_combo = QComboBox()
        for name in PRESETS.keys():
            self.preset_combo.addItem(name)
        self.preset_combo.setMinimumWidth(200)
        self.preset_combo.currentIndexChanged.connect(self.apply_preset)
        preset_layout.addWidget(self.preset_combo)

        preset_layout.addStretch()
        cl.addWidget(self.preset_group)

        # Color rows (scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        rows_widget = QWidget()
        rows_layout = QVBoxLayout(rows_widget)
        rows_layout.setSpacing(6)

        self.state_group = QGroupBox("Oberfläche")
        state_layout = QVBoxLayout(self.state_group)

        self.color_rows = {}
        # Only the colors worth touching - everything else derives from these
        base_keys = ("accent", "bg", "bg_panel", "bg_card", "border", "text", "text_muted")
        for key in base_keys:
            row = ColorRow(key, COLOR_LABELS.get(key, key), self.current_colors[key])
            row.color_changed.connect(lambda val, k=key: self.on_color_changed(k, val))
            state_layout.addWidget(row)
            self.color_rows[key] = row

        rows_layout.addWidget(self.state_group)

        self.status_color_group = QGroupBox("Status-Farben")
        status_layout = QVBoxLayout(self.status_color_group)
        for key in ("success", "error", "warning"):
            row = ColorRow(key, COLOR_LABELS.get(key, key), self.current_colors[key])
            row.color_changed.connect(lambda val, k=key: self.on_color_changed(k, val))
            status_layout.addWidget(row)
            self.color_rows[key] = row

        rows_layout.addWidget(self.status_color_group)

        self.kitt_group = QGroupBox("K.I.T.T. Lauflicht")
        kitt_layout = QVBoxLayout(self.kitt_group)
        for key in ("kitt_focus", "kitt_trail2", "kitt_trail1", "kitt_off"):
            row = ColorRow(key, COLOR_LABELS.get(key, key), self.current_colors[key])
            row.color_changed.connect(lambda val, k=key: self.on_color_changed(k, val))
            kitt_layout.addWidget(row)
            self.color_rows[key] = row

        rows_layout.addWidget(self.kitt_group)
        rows_layout.addStretch()

        scroll.setWidget(rows_widget)
        cl.addWidget(scroll)

        self.colors_tab_index = self.tabs.addTab(self.colors_tab, "Farben")

    def _setup_advanced_tab(self):
        self.advanced_tab = QWidget()
        al = QVBoxLayout(self.advanced_tab)

        self.adv_group = QGroupBox("Erweitert")
        adv_layout = QVBoxLayout(self.adv_group)

        self.always_on_top_chk = QCheckBox("Fenster immer im Vordergrund")
        self.always_on_top_chk.toggled.connect(lambda val: self._save_toggle("always_on_top", val))
        adv_layout.addWidget(self.always_on_top_chk)

        self.check_updates_chk = QCheckBox("Automatisch nach Updates suchen")
        self.check_updates_chk.toggled.connect(lambda val: self._save_toggle("check_updates", val))
        adv_layout.addWidget(self.check_updates_chk)

        # --- Monitor / Vollscreen ---
        from PyQt6.QtWidgets import QApplication
        screens = QApplication.screens()
        screen_names = [f"Monitor {i+1}: {s.name()} ({s.size().width()}x{s.size().height()})" for i, s in enumerate(screens)]

        self.monitor_combo = QComboBox()
        self.monitor_combo.addItems(screen_names)
        self.monitor_combo.currentIndexChanged.connect(self.on_monitor_changed)
        adv_layout.addWidget(QLabel("Start-Monitor:"))
        adv_layout.addWidget(self.monitor_combo)

        self.fullscreen_chk = QCheckBox("Launcher im Vollbild starten")
        self.fullscreen_chk.toggled.connect(self.on_fullscreen_changed)
        adv_layout.addWidget(self.fullscreen_chk)

        al.addWidget(self.adv_group)
        al.addStretch()
        self.advanced_tab_index = self.tabs.addTab(self.advanced_tab, "Erweitert")

    # ---------------- Data ----------------
    def _save_toggle(self, key, value):
        self.config[key] = value
        save_config(self.config)

    def on_monitor_changed(self, idx):
        self.config['monitor_index'] = int(idx)
        save_config(self.config)

    def on_fullscreen_changed(self, checked):
        self.config['fullscreen'] = bool(checked)
        save_config(self.config)

    def save_display_settings(self):
        self.config['monitor_index'] = self.monitor_combo.currentIndex()
        self.config['fullscreen'] = self.fullscreen_chk.isChecked()
        save_config(self.config)

    def on_sync_toggled(self, checked):
        self.config['sync_enabled'] = bool(checked)
        if checked:
            self.config['update_channel'] = 'specific/feature/redm-physical-player-extension'
        else:
            self.config['update_channel'] = 'production'
        save_config(self.config)
        channel = self.config['update_channel']
        self._apply_update_channel(channel)
        self._update_sync_channel_label(channel)
        QMessageBox.information(self, "Sync",
                                "Sync wurde %s." % ("aktiviert" if checked else "deaktiviert"))

    def _apply_update_channel(self, channel):
        """Write the update channel to the RedM CitizenFX.ini."""
        try:
            localappdata = os.environ.get('LOCALAPPDATA', '')
            ini_path = os.path.join(localappdata, 'RedM', 'RedM.app', 'CitizenFX.ini')
            content = ""
            if os.path.exists(ini_path):
                with open(ini_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            lines = content.splitlines()
            new_lines = []
            updated = False
            for line in lines:
                if line.strip().lower().startswith('updatechannel='):
                    new_lines.append('UpdateChannel=%s' % channel)
                    updated = True
                else:
                    new_lines.append(line)
            if not updated:
                new_lines.append('UpdateChannel=%s' % channel)
            parent = os.path.dirname(ini_path)
            if parent and not os.path.exists(parent):
                os.makedirs(parent, exist_ok=True)
            with open(ini_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new_lines) + '\n')
        except Exception:
            pass

    def _update_sync_channel_label(self, channel):
        self.sync_label.setText("Aktueller Update-Kanal: %s" % channel)

    def load_settings(self):
        self.config = load_config()
        for key, chk in {**self.auto_chks, **self.install_chks}.items():
            chk.setChecked(self.config.get(key, False))
        self.always_on_top_chk.setChecked(self.config.get('always_on_top', False))
        self.check_updates_chk.setChecked(self.config.get('check_updates', True))
        sync_enabled = self.config.get('sync_enabled', False)
        self.sync_checkbox.blockSignals(True)
        self.sync_checkbox.setChecked(sync_enabled)
        self.sync_checkbox.blockSignals(False)
        channel = self.config.get('update_channel', 'specific/feature/redm-physical-player-extension' if sync_enabled else 'production')
        self._update_sync_channel_label(channel)

        # display: monitor index and fullscreen
        monitor_idx = self.config.get('monitor_index', 0)
        self.monitor_combo.blockSignals(True)
        self.monitor_combo.setCurrentIndex(int(monitor_idx))
        self.monitor_combo.blockSignals(False)
        self.fullscreen_chk.blockSignals(True)
        self.fullscreen_chk.setChecked(bool(self.config.get('fullscreen', False)))
        self.fullscreen_chk.blockSignals(False)

        lang = self.config.get('language', 'de')
        idx = self.lang_combo.findData(lang)
        if idx >= 0:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)

        self.current_colors = merge_colors(self.config.get("ui_colors"))
        for key, row in self.color_rows.items():
            row.set_value(self.current_colors[key])

        # branding
        self._brand_title = self.config.get('branding_title', 'ZAUBERPOETS LAUNCHER')
        self._brand_logo = self.config.get('branding_logo', '')
        self._brand_show_logo = self.config.get('branding_show_logo', True)
        if hasattr(self, 'brand_title_input'):
            self.brand_title_input.blockSignals(True)
            self.brand_title_input.setText(self._brand_title)
            self.brand_title_input.blockSignals(False)
            self.logo_path_label.setText(
                Path(self._brand_logo).name if self._brand_logo else "kein Logo")
            self.logo_show_chk.blockSignals(True)
            self.logo_show_chk.setChecked(self._brand_show_logo)
            self.logo_show_chk.blockSignals(False)

        if hasattr(self, "font_family_combo"):
            self._refresh_font_widgets()

    # ---------- Voice plugin mapping ----------
    def get_plugin_map(self):
        if not isinstance(self.voice_plugin_map, dict):
            self.voice_plugin_map = {}
        return self.voice_plugin_map

    def on_plugin_changed(self, plugin, checked):
        if not checked:
            return
        self.active_plugin = plugin
        self.get_plugin_map()['active'] = plugin
        self.config['voice_plugin_map'] = self.get_plugin_map()
        try:
            save_config(self.config)
        except Exception:
            pass
        self.apply_active_plugin()

    def apply_active_plugin(self):
        """Install/enable the currently selected voice plugin."""
        from launcher_core import apply_voice_plugin_choice
        if self.active_plugin in (None, 'none', ''):
            return
        try:
            game_mode = self.config.get('game_mode', GAME_MODE_REDM)
            ts_path = find_teamspeak()
            apply_voice_plugin_choice(self.active_plugin, game_mode,
                                      ts_path=ts_path, log_callback=None)
        except Exception:
            pass

    def refresh_map_list(self):
        """Show every mapping with all four of its parts."""
        self.map_list.clear()
        for server, entry in refresh_voice_plugin_map_data(self.get_plugin_map()):
            if server == 'active':
                continue
            norm = normalize_mapping_entry(entry)
            parts = []
            ts = norm.get('ts')
            if ts:
                parts.append('TS: %s' % (ts.get('name') or ts.get('host') or ''))
            else:
                parts.append('TS: -')
            nick = norm.get('nickname')
            parts.append('Nick: %s' % (nick if nick else '-'))
            parts.append('Plugin: %s' % norm.get('plugin'))
            self.map_list.addItem('%s  |  %s' % (server, '  |  '.join(parts)))
            # remember the server name on the item for later lookup
            self.map_list.item(self.map_list.count() - 1).setData(
                Qt.ItemDataRole.UserRole, server)

    def _servers_for_dialog(self):
        servers = self.config.get('servers') or []
        return [s for s in servers if isinstance(s, dict) and s.get('name')]

    def _ts_servers(self):
        servers = (self.config.get('teamspeak_servers')
                   or self.config.get('ts_servers') or [])
        return [s for s in servers if isinstance(s, dict) and s.get('host')]

    def _selected_mapping(self):
        item = self.map_list.currentItem()
        if not item:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def add_mapping(self):
        from ..widgets.voice_map_dialog import VoiceMapDialog
        dlg = VoiceMapDialog(self._servers_for_dialog(), self._ts_servers(),
                             self.active_plugin, self)
        if not dlg.exec():
            return
        data = dlg.get_data()
        if not data:
            return
        self._store_mapping(*data)
        self.refresh_map_list()

    def _store_mapping(self, server, ts_index, nickname, plugin):
        entry = {
            'plugin': plugin or 'none',
            'ts': None,
            'nickname': nickname or '',
        }
        if ts_index is not None:
            servers = self._ts_servers()
            if 0 <= ts_index < len(servers):
                entry['ts'] = dict(servers[ts_index])
        self.get_plugin_map()[server] = entry
        self.config['voice_plugin_map'] = self.get_plugin_map()
        try:
            save_config(self.config)
        except Exception:
            pass

    def edit_mapping(self):
        from ..widgets.voice_map_dialog import VoiceMapDialog
        from launcher_core import normalize_mapping_entry
        server = self._selected_mapping()
        if not server:
            QMessageBox.information(self, "Info", "Bitte einen Eintrag auswaehlen.")
            return
        norm = normalize_mapping_entry(self.get_plugin_map().get(server))
        dlg = VoiceMapDialog(self._servers_for_dialog(), self._ts_servers(),
                             norm.get('plugin', 'saltychat'), self,
                             editing={'server': server,
                                      'ts': norm.get('ts'),
                                      'nickname': norm.get('nickname', '')})
        if not dlg.exec():
            return
        data = dlg.get_data()
        if not data:
            return
        self._store_mapping(*data)
        self.refresh_map_list()

    def remove_mapping(self):
        server = self._selected_mapping()
        if not server:
            return
        self.get_plugin_map().pop(server, None)
        self.config['voice_plugin_map'] = self.get_plugin_map()
        try:
            save_config(self.config)
        except Exception:
            pass
        self.refresh_map_list()

    def apply_mapping_for(self, server):
        """Return the mapped plugin for a server dict, if any."""
        from launcher_core import get_plugin_for_current_server
        return get_plugin_for_current_server(server, self.get_plugin_map())

    def retranslate_voice_map(self):
        pass

    def run_setup_wizard(self):
        """Open the setup wizard from the settings panel."""
        if SetupWizard is None:
            QMessageBox.information(self, "Setup", "Einrichtungs-Assistent nicht verfuegbar.")
            return
        try:
            completed = SetupWizard.run_wizard(self, self.config)
        except Exception as e:
            QMessageBox.warning(self, "Setup", "Einrichtungs-Assistent Fehler: %s" % e)
            return
        if completed:
            self.load_settings()
            self.colors_changed.emit(dict(self.current_colors))
            lang = self.config.get('language', 'de')
            self.language_changed.emit(lang)

    def save_settings(self):
        for key, chk in {**self.auto_chks, **self.install_chks}.items():
            self.config[key] = chk.isChecked()
        self.config['always_on_top'] = self.always_on_top_chk.isChecked()
        self.config['check_updates'] = self.check_updates_chk.isChecked()

        # persist colors
        self.current_colors = save_colors(self.current_colors, self.config)
        save_config(self.config)
        self.colors_changed.emit(dict(self.current_colors))

        QMessageBox.information(self, "Gespeichert", "Einstellungen wurden gespeichert!")

    # ---------------- Language ----------------
    def on_language_changed(self, index):
        if index < 0:
            return
        lang = self.lang_combo.itemData(index) or self.lang_combo.currentText()
        self.config['language'] = lang
        save_config(self.config)
        self.language_changed.emit(lang)

    # ---------------- Colors ----------------
    def on_color_changed(self, key, value):
        self.current_colors[key] = value
        # live preview so the user sees the effect immediately
        self.colors_changed.emit(dict(self.current_colors))

    def apply_preset(self, index):
        name = self.preset_combo.currentText()
        preset = PRESETS.get(name)
        if not preset:
            return
        new_colors = merge_colors({**self.current_colors, **preset})
        self.current_colors = new_colors
        for key, row in self.color_rows.items():
            row.set_value(new_colors[key])
        self.colors_changed.emit(dict(new_colors))

    def reset_to_defaults(self):
        self.current_colors = dict(DEFAULT_COLORS)
        for key, row in self.color_rows.items():
            row.set_value(DEFAULT_COLORS[key])
        self.colors_changed.emit(dict(self.current_colors))

    # ---------------- i18n ----------------
    def retranslate(self):
        from launcher_core import t
        self.save_btn.setText(t("save", "Einstellungen speichern") if t("save", "") != "" else "Einstellungen speichern")
        self.reset_btn.setText(t("reset", "Zurücksetzen"))
        self.paths_group.setTitle(t("game_paths", "Game Pfade"))
        self.lang_group.setTitle(t("language", "Sprache"))
        self.autostart_group.setTitle(t("autostart", "Autostart Aktionen"))
        self.install_group.setTitle(t("installation", "Automatische Installation"))
        self.preset_group.setTitle(t("presets", "Voreinstellungen"))
        self.state_group.setTitle(t("interface", "Oberfläche"))
        self.status_color_group.setTitle(t("status_colors", "Status-Farben"))
        self.kitt_group.setTitle(t("kitt_scanner", "K.I.T.T. Lauflicht"))
        self.adv_group.setTitle(t("advanced", "Erweitert"))

        self.tabs.setTabText(self.general_tab_index, t("general", "Allgemein"))
        self.tabs.setTabText(self.autostart_tab_index, t("autostart", "Autostart"))
        self.tabs.setTabText(self.install_tab_index, t("installation", "Installation"))
        self.tabs.setTabText(self.font_tab_index, t("fonts", "Schriften"))
        self.preset_font_group.setTitle(t("presets", "Voreinstellungen"))
        self.font_base_group.setTitle(t("font", "Schrift"))
        self.font_mode_group.setTitle(t("per_mode", "Pro Spielmodus"))
        self.tabs.setTabText(self.branding_tab_index, t("branding", "Logo & Titel"))
        self.brand_title_group.setTitle(t("branding_title", "Titel ueber dem Lauflicht"))
        self.brand_logo_group.setTitle(t("branding_logo", "Logo unter dem Titel"))
        self.logo_choose_btn.setText(t("logo_choose", "Logo waehlen"))
        self.logo_clear_btn.setText(t("logo_remove", "Entfernen"))
        self.logo_show_chk.setText(t("logo_show", "Logo anzeigen"))
        self.icon_choose_btn.setText(t("icon_choose", "Symbol waehlen"))
        self.icon_reset_btn.setText(t("icon_default", "Standard"))
        self.shortcut_btn.setText(t("shortcut", "Desktop-Verknuepfung"))
        self.tabs.setTabText(self.colors_tab_index, t("colors", "Farben"))
        self.plugin_group.setTitle(t("aktives_voice_plugin", "Aktives Voice Plugin"))
        self.map_group.setTitle(t("server_plugin_mapping", "Server zu Voice Plugin"))
        self.tabs.setTabText(self.voice_tab_index, t("voice", "Voice"))
        self.tabs.setTabText(self.advanced_tab_index, t("advanced", "Erweitert"))
