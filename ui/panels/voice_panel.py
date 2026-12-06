#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TeamSpeak / Voice section.

Mirrors the original launcher: TeamSpeak server selection, favorite scan,
connect and username. Voice *plugin* choice is part of Optionen. Installation
buttons live in the Installation section only.
"""

from pathlib import Path
import threading
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QLineEdit,
                             QComboBox, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from ..tooltip import ToolTip
from launcher_core import (load_config, save_config, find_teamspeak,
                           is_teamspeak_running, scan_ts_favorites,
                           connect_teamspeak_to_outbackveil as connect_teamspeak_to_server)


class VoicePanel(QWidget):
    _scan_done_sig = pyqtSignal(list, object)   # servers, error
    _connect_done_sig = pyqtSignal(object)      # (ok, msg)

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.ts_servers = self._load_ts_servers()
        self._scan_done_sig.connect(self._scan_finished)
        self._connect_done_sig.connect(self._connect_finished)
        self.setup_ui()
        self.run_scan()
        self.refresh_status()

    def _load_ts_servers(self):
        servers = self.config.get('teamspeak_servers') or self.config.get('ts_servers') or []
        if not servers:
            servers = [
                {"name": "Dundee Development", "address": "voice.wh-rp.de"},
            ]
        return servers

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # ---- Server row ----
        sel_row = QHBoxLayout()
        sel_row.setSpacing(6)

        self.ts_combo = QComboBox()
        self.ts_combo.setMinimumHeight(34)
        for s in self.ts_servers:
            self.ts_combo.addItem(s.get('name', ''), s.get('address', ''))
        if self.ts_servers:
            self.ts_combo.setCurrentIndex(0)
        ToolTip(self.ts_combo, "server_list", "Verfügbare TeamSpeak-Server auswählen")
        sel_row.addWidget(self.ts_combo, stretch=1)

        self.scan_btn = QPushButton("🔎 Scan")
        self.scan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.scan_btn.clicked.connect(self.run_scan)
        ToolTip(self.scan_btn, "scan_ts_favorites", "TeamSpeak-Favoriten scannen")
        sel_row.addWidget(self.scan_btn)

        self.connect_btn = QPushButton("🔗 Connect")
        self.connect_btn.setObjectName("primaryBtn")
        self.connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connect_btn.clicked.connect(self.connect_ts)
        ToolTip(self.connect_btn, "ts_connect", "Mit dem gewählten TeamSpeak-Server verbinden")
        sel_row.addWidget(self.connect_btn)

        layout.addLayout(sel_row)

        # ---- Path + status ----
        self.ts_path_label = QLabel("")
        self.ts_path_label.setObjectName("subtitleLabel")
        layout.addWidget(self.ts_path_label)

        self.ts_status = QLabel("")
        self.ts_status.setObjectName("subtitleLabel")
        layout.addWidget(self.ts_status)

        # ---- Username ----
        user_row = QHBoxLayout()
        user_row.setSpacing(6)

        self._user_label = QLabel("TS Username:")
        user_row.addWidget(self._user_label)

        self.ts_username = QLineEdit(self.config.get('ts_username', ''))
        self.ts_username.setPlaceholderText("Dein Name")
        self.ts_username.setMinimumHeight(34)
        ToolTip(self.ts_username, "ts_username", "Dein TeamSpeak Benutzername")
        user_row.addWidget(self.ts_username, stretch=1)

        self.save_user_btn = QPushButton("Speichern")
        self.save_user_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_user_btn.clicked.connect(self.save_username)
        ToolTip(self.save_user_btn, "save_ts", "TS Benutzername speichern")
        user_row.addWidget(self.save_user_btn)

        layout.addLayout(user_row)

    # ---------- helpers ----------
    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def run_scan(self):
        """Scan TeamSpeak favorites and refresh the combo (thread-safe)."""
        self.scan_btn.setText("Scan...")
        self.scan_btn.setEnabled(False)

        def do():
            found = []
            error = None
            try:
                found = scan_ts_favorites(log_callback=self.emit_log) or []
            except Exception as e:
                error = str(e)
            finally:
                self._scan_done_sig.emit(found, error)

        threading.Thread(target=do, daemon=True).start()

    def emit_log(self, message):
        try:
            import launcher_core
            launcher_core._log(str(message))
        except Exception:
            pass

    def _scan_finished(self, servers, error):
        self.scan_btn.setText("🔎 Scan")
        self.scan_btn.setEnabled(True)

        if error:
            self.ts_status.setText(f"Scan fehlgeschlagen: {error}")
            return
        if not servers:
            self.ts_status.setText("Keine TeamSpeak-Favoriten gefunden")
            return

        # A favourite may carry the TeamSpeak nickname -> prefill the field
        for srv in servers:
            nick = srv.get("nickname")
            if nick and not self.ts_username.text().strip():
                self.ts_username.setText(nick)
                break

        self.ts_servers = servers
        self.config['teamspeak_servers'] = servers
        try:
            save_config(self.config)
        except Exception:
            pass

        current = self.ts_combo.currentData()
        self.ts_combo.clear()
        for srv in servers:
            self.ts_combo.addItem(srv.get('name', ''), srv.get('host', ''))
        idx = self.ts_combo.findData(current) if current else -1
        self.ts_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.ts_status.setText(f"{len(servers)} TeamSpeak-Server gefunden")

    def connect_ts(self):
        address = self.ts_combo.currentData()
        if not address:
            QMessageBox.warning(self, "Fehler", "Kein Server ausgewählt")
            return

        username = self.ts_username.text().strip()
        self.connect_btn.setText("Verbinde...")
        self.connect_btn.clearFocus()   # Fokus vom Button löschen, bevor er disabled wird
        self.connect_btn.setEnabled(False)

        def do():
            result = None
            try:
                ts_path = find_teamspeak()
                result = connect_teamspeak_to_server(
                    parse_host(address), parse_port(address), username, ts_path
                )
            except Exception as e:
                result = (False, str(e))
            finally:
                self._connect_done_sig.emit(result)

        threading.Thread(target=do, daemon=True).start()

    def _connect_finished(self, result):
        self.connect_btn.setText("🔗 Connect")
        self.connect_btn.setEnabled(True)
        ok, msg = result
        self.ts_status.setText(msg)
        if not ok:
            QMessageBox.warning(self, "Verbindung", msg)

    def save_username(self):
        self.config['ts_username'] = self.ts_username.text().strip()
        save_config(self.config)
        self.save_user_btn.setText("✓")
        QTimer.singleShot(1500, lambda: self.save_user_btn.setText(self.tr("save", "Speichern")))

    def refresh_status(self):
        found = find_teamspeak()
        self.ts_path_label.setText(
            "TeamSpeak: " + ("✓ Gefunden" if found else "✗ Nicht gefunden"))
        self.ts_status.setText(
            "TeamSpeak läuft" if is_teamspeak_running() else "TeamSpeak nicht verbunden")

    def retranslate(self):
        self._user_label.setText(self.tr("ts_username", "TS Username:"))
        self.save_user_btn.setText(self.tr("save", "Speichern"))
        self.refresh_status()


def parse_host(address):
    """Extract the host from an address like host:port or a full URL."""
    if not address:
        return ""
    addr = address
    if "://" in addr:
        addr = addr.split("://", 1)[1]
    if "/" in addr:
        addr = addr.split("/", 1)[0]
    if ":" in addr:
        addr = addr.rsplit(":", 1)[0]
    return addr


def parse_port(address, default=9987):
    """Extract the port from an address like host:port."""
    if not address:
        return default
    addr = address
    if "://" in addr:
        addr = addr.split("://", 1)[1]
    if "/" in addr:
        addr = addr.split("/", 1)[0]
    if ":" in addr:
        try:
            return int(addr.rsplit(":", 1)[1])
        except ValueError:
            return default
    return default