#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Home Panel - Main welcome panel with launch controls (full feature parity with tkinter variant)
K.I.T.T. scanner runs inline below the title/subtitle.
"""

from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame, QLineEdit,
                             QCheckBox, QGroupBox, QScrollArea,
                             QMessageBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from ..tooltip import ToolTip
from ..kitt_scanner import KittScanner
from launcher_core import (GAME_MODE_REDM, GAME_MODE_FIVEM, find_redm, find_fivem,
                           is_steam_running, is_teamspeak_running, check_game_status,
                           clear_cache, get_cache_size,
                           CACHE_PATH, CACHE_FOLDERS, format_size, load_config, save_config)


class HomePanel(QWidget):
    launch_requested = pyqtSignal(str, bool)  # game_mode, clear_cache
    mode_changed = pyqtSignal(str)            # game_mode - lets typography swap

    _MODE_LABELS = {GAME_MODE_REDM: "REDM", GAME_MODE_FIVEM: "FIVEM"}

    def __init__(self, colors=None, standalone=True):
        super().__init__()
        self.game_mode = GAME_MODE_REDM
        self.redm_version = "Stable"
        self.config = load_config()
        self.colors = colors or {}
        self.standalone = standalone
        self.setup_ui()
        self.start_status_timer()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        cl = QVBoxLayout(content)
        cl.setSpacing(16)

        # --- Game Mode Switch ---
        mode_group = QGroupBox("Spiel-Modus")
        mode_layout = QHBoxLayout(mode_group)

        self.redm_btn = QPushButton("🎮 RedM\n(TeamSpeak)")
        self.redm_btn.setObjectName("modeBtn")
        self.redm_btn.setCheckable(True)
        self.redm_btn.setChecked(True)
        self.redm_btn.setMinimumHeight(70)
        self.redm_btn.clicked.connect(lambda: self.switch_game_mode(GAME_MODE_REDM))
        ToolTip(self.redm_btn, "start_rp", "RedM Modus wählen")
        mode_layout.addWidget(self.redm_btn)

        self.fivem_btn = QPushButton("🎮 FiveM\n(Mumble)")
        self.fivem_btn.setObjectName("modeBtn")
        self.fivem_btn.setCheckable(True)
        self.fivem_btn.setMinimumHeight(70)
        self.fivem_btn.clicked.connect(lambda: self.switch_game_mode(GAME_MODE_FIVEM))
        ToolTip(self.fivem_btn, "start_rp", "FiveM Modus wählen")
        mode_layout.addWidget(self.fivem_btn)

        cl.addWidget(mode_group)

        # --- Version / channel selector (RedM and FiveM) ---
        self.version_group = QGroupBox("Client Version")
        version_layout = QHBoxLayout(self.version_group)

        # RedM: Stable / Unstable / Beta   FiveM: Stable / Beta / Latest
        self.version_labels = {
            GAME_MODE_REDM: [
                ("Stable", "Stable", "#2ecc71"),
                ("Unstable", "Unstable", "#f1c40f"),
                ("Beta", "Beta", "#e74c3c"),
            ],
            GAME_MODE_FIVEM: [
                ("Stable", "Stable", "#2ecc71"),
                ("Beta", "Beta", "#f1c40f"),
                ("Latest", "Latest", "#e74c3c"),
            ],
        }

        self.version_buttons = {}
        for val, label, color in self.version_labels[GAME_MODE_REDM]:
            btn = QPushButton(label)
            btn.setObjectName("versionBtn")
            btn.setProperty("versionColor", color)
            btn.setCheckable(True)
            btn.setChecked(val == self.redm_version)
            btn.setMinimumHeight(40)
            btn.clicked.connect(lambda checked, v=val: self.select_version(v))
            self.version_buttons[val] = btn
            version_layout.addWidget(btn)

        self.update_version_styles()
        cl.addWidget(self.version_group)

        # --- Launch Buttons ---
        launch_group = QGroupBox("Start")
        launch_layout = QVBoxLayout(launch_group)

        btn_row = QHBoxLayout()

        self.start_btn = QPushButton("🎮 STARTE RP!")
        self.start_btn.setObjectName("primaryBtn")
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.start_btn.clicked.connect(lambda: self.launch_game(clear_cache=True))
        ToolTip(self.start_btn, "start_rp")
        btn_row.addWidget(self.start_btn)

        self.keep_cache_btn = QPushButton("⚡ MIT CACHE")
        self.keep_cache_btn.setMinimumHeight(50)
        self.keep_cache_btn.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.keep_cache_btn.clicked.connect(lambda: self.launch_game(clear_cache=False))
        ToolTip(self.keep_cache_btn, "start_with_cache")
        btn_row.addWidget(self.keep_cache_btn)

        launch_layout.addLayout(btn_row)

        action_row = QHBoxLayout()

        self.refresh_btn = QPushButton("🔄 AKTUALISIEREN")
        self.refresh_btn.setMinimumHeight(40)
        self.refresh_btn.clicked.connect(self.refresh_cache_status)
        ToolTip(self.refresh_btn, "refresh_cache")
        action_row.addWidget(self.refresh_btn)

        action_row.addStretch()
        launch_layout.addLayout(action_row)

        cl.addWidget(launch_group)

        # --- Cache Status ---
        cache_group = QGroupBox("Cache")
        cache_layout = QHBoxLayout(cache_group)

        self.cache_status = QLabel("Cache: Prüfe...")
        self.cache_status.setObjectName("subtitleLabel")
        cache_layout.addWidget(self.cache_status)
        cache_layout.addStretch()

        self.clear_cache_btn = QPushButton("CACHE LEEREN")
        self.clear_cache_btn.clicked.connect(self.clear_cache_action)
        ToolTip(self.clear_cache_btn, "clear_cache")
        cache_layout.addWidget(self.clear_cache_btn)

        cl.addWidget(cache_group)

        # --- Direct Connect ---
        dc_group = QGroupBox("Direkt Verbinden")
        dc_layout = QHBoxLayout(dc_group)

        self.direct_connect = QLineEdit()
        self.direct_connect.setPlaceholderText("IP:Port oder Server-Adresse")
        self.direct_connect.setMinimumHeight(40)
        ToolTip(self.direct_connect, "direct_connect", "Server-Adresse eingeben (z.B. 185.45.149.40:30120)")
        dc_layout.addWidget(self.direct_connect)

        dc_btn = QPushButton("Verbinden")
        dc_btn.setMinimumHeight(40)
        dc_btn.setObjectName("primaryBtn")
        dc_btn.clicked.connect(self.direct_connect_action)
        ToolTip(dc_btn, "connect_now")
        dc_layout.addWidget(dc_btn)

        cl.addWidget(dc_group)

        # --- Status ---
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout(status_group)

        self.steam_status = QLabel("Steam: Prüfe...")
        self.steam_status.setObjectName("subtitleLabel")
        status_layout.addWidget(self.steam_status)

        self.game_status = QLabel(f"{self._MODE_LABELS.get(self.game_mode, 'REDM')}: Prüfe...")
        self.game_status.setObjectName("subtitleLabel")
        status_layout.addWidget(self.game_status)

        self.ts_status = QLabel("TeamSpeak: Prüfe...")
        self.ts_status.setObjectName("subtitleLabel")
        status_layout.addWidget(self.ts_status)

        self.admin_status = QLabel("Admin: Prüfe...")
        self.admin_status.setObjectName("subtitleLabel")
        status_layout.addWidget(self.admin_status)

        cl.addWidget(status_group)

        cl.addStretch()
        if self.standalone:
            scroll.setWidget(content)
            layout.addWidget(scroll)
        else:
            layout.addWidget(content)

    # ---------- Colors ----------
    def apply_colors(self, colors):
        """Re-theme the panel when the user changes colors."""
        self.colors = colors or {}

    # ---------- K.I.T.T. ----------


    # ---------- Mode ----------
    def switch_game_mode(self, mode):
        self.game_mode = mode
        self.mode_changed.emit(mode)
        self.redm_btn.setChecked(mode == GAME_MODE_REDM)
        self.fivem_btn.setChecked(mode == GAME_MODE_FIVEM)
        self.rebuild_version_buttons()
        self.start_btn.setText("🎮 STARTE RP!" if mode == GAME_MODE_REDM else "🎮 STARTE FIVEM!")
        self.game_status.setText(f"{self.game_mode.upper()}: Prüfe...")
        self.update_status_labels()

    def rebuild_version_buttons(self):
        """Swap the channel buttons for the current game mode."""
        mode = self.game_mode
        if getattr(self, '_version_mode', None) == mode:
            return
        self._version_mode = mode

        wanted = self.version_labels[mode]
        # drop old buttons
        layout = self.version_group.layout()
        for btn in list(self.version_buttons.values()):
            layout.removeWidget(btn)
            btn.deleteLater()
        self.version_buttons = {}

        if self.redm_version not in [v for v, _, _ in wanted]:
            self.redm_version = "Stable"

        for val, label, color in wanted:
            btn = QPushButton(label)
            btn.setObjectName("versionBtn")
            btn.setProperty("versionColor", color)
            btn.setCheckable(True)
            btn.setChecked(val == self.redm_version)
            btn.setMinimumHeight(40)
            btn.clicked.connect(lambda checked, v=val: self.select_version(v))
            self.version_buttons[val] = btn
            layout.addWidget(btn)

        self.update_version_styles()

    def select_version(self, version):
        self.redm_version = version
        self.update_version_styles()

    def update_version_styles(self):
        """Keep the semantic channel colors (green/yellow/red) - never the accent."""
        colors = {
            "Stable": "#2ecc71",
            "Unstable": "#f1c40f",
            "Beta": "#e74c3c",
        }
        text = {"Unstable": "#1a1a1a"}
        for val, btn in self.version_buttons.items():
            base = colors.get(val, "#3C3C3C")
            fg = text.get(val, "#FFFFFF")
            if val == self.redm_version:
                btn.setStyleSheet(
                    f"background-color: {base}; color: {fg}; border: 2px solid {base}; "
                    "border-radius: 6px; font-weight: bold;")
            else:
                btn.setStyleSheet(
                    f"background-color: transparent; color: {base}; border: 2px solid {base}; "
                    "border-radius: 6px;")

    # ---------- Launch ----------
    def launch_game(self, clear_cache=True):
        self.launch_requested.emit(self.game_mode, clear_cache)

    # ---------- Status ----------
    def start_status_timer(self):
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status_labels)
        self.status_timer.start(5000)
        self.update_status_labels()
        self.refresh_cache_status()

    def update_status_labels(self):
        try:
            steam_ok = is_steam_running()
            self.steam_status.setText(f"Steam: {'✅ Läuft' if steam_ok else '❌ Nicht gestartet'}")
            self.steam_status.setStyleSheet("")  # rely on QSS subtitleLabel

            game_ok = check_game_status(self.game_mode, find_redm(), find_fivem())
            self.game_status.setText(f"{self.game_mode.upper()}: {'✅ Läuft' if game_ok else '❌ Nicht gestartet'}")

            ts_ok = is_teamspeak_running()
            self.ts_status.setText(f"TeamSpeak: {'✅ Verbunden' if ts_ok else '❌ Nicht verbunden'}")

            try:
                from launcher_core import is_admin
                admin = is_admin()
                self.admin_status.setText(f"Admin: {'✅ JA' if admin else '❌ NEIN'}")
            except Exception:
                pass
        except Exception:
            pass

    def refresh_cache_status(self):
        try:
            if CACHE_PATH.exists():
                self.cache_status.setText(f"Cache: {format_size(get_cache_size(CACHE_PATH))}")
            else:
                self.cache_status.setText("Cache: Nicht gefunden")
        except Exception:
            self.cache_status.setText("Cache: Fehler")

    def clear_cache_action(self):
        self.clear_cache_btn.setText("Lösche...")
        self.clear_cache_btn.setEnabled(False)

        def do_clear():
            try:
                from launcher_core import CACHE_PATH, CACHE_FOLDERS
                clear_cache(CACHE_PATH, CACHE_FOLDERS)
                self.refresh_cache_status()
            finally:
                self.clear_cache_btn.setText("CACHE LEEREN")
                self.clear_cache_btn.setEnabled(True)

        import threading
        threading.Thread(target=do_clear, daemon=True).start()

    def direct_connect_action(self):
        target = self.direct_connect.text().strip()
        if not target:
            return
        # Parse host:port from target if present
        if ':' in target:
            host, port_str = target.rsplit(':', 1)
            try:
                port = int(port_str)
            except ValueError:
                port = 30120
        else:
            host = target
            port = 30120

        from launcher_core import find_redm, find_fivem, direct_connect_to_server
        redm_path = find_redm() if self.game_mode == 'redm' else None
        fivem_path = find_fivem() if self.game_mode == 'fivem' else None

        try:
            ok = direct_connect_to_server(
                self.game_mode, target, redm_path=redm_path, fivem_path=fivem_path)
            if ok:
                QMessageBox.information(self, "Verbunden", f"Mit {target} verbunden")
            else:
                QMessageBox.warning(self, "Verbindungsfehler", f"Konnte nicht mit {target} verbinden")
        except Exception as e:
            QMessageBox.critical(self, "Fehler", str(e))

    # ---------- i18n ----------
    def retranslate(self):
        from launcher_core import t
        self.start_btn.setText(t("starte_rp", "STARTE RP!"))
        self.keep_cache_btn.setText(t("mit_cache", "⚡ MIT CACHE"))
        self.refresh_btn.setText(t("aktualisieren", "🔄 AKTUALISIEREN"))
        self.clear_cache_btn.setText(t("cache_leeren", "CACHE LEEREN"))
        self.direct_connect.setPlaceholderText(t("direkt_verbinden", "IP:Port oder Server-Adresse"))
        self.update_status_labels()