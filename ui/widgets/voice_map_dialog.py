#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dialog for a full server mapping: game server -> TeamSpeak server ->
TeamSpeak nickname -> voice plugin."""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QComboBox, QPushButton, QDialogButtonBox,
                             QLabel)


class VoiceMapDialog(QDialog):
    """Ask for the game server, the TeamSpeak server to use, the nickname to
    use there and the voice plugin - all per server, all optional."""

    def __init__(self, game_servers, ts_servers, current_plugin="saltychat",
                 parent=None, editing=None):
        super().__init__(parent)
        self.setWindowTitle("Server Zuordnung")
        self.setMinimumWidth(520)
        self.setStyleSheet(
            "background-color: #303030; color: #FFFFFF; font-family: 'Segoe UI';")
        self._current = dict(editing) if editing else None
        self._ts_servers = ts_servers or []

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # ---- game server ----
        self.server_combo = QComboBox()
        names = [s.get("name", "") for s in (game_servers or []) if s.get("name")]
        if self._current and self._current.get("server"):
            self.server_combo.addItems([self._current["server"]])
            self.server_combo.setEnabled(False)
        elif names:
            self.server_combo.addItems(names)
        else:
            self.server_combo.setEditable(True)
        form.addRow("Server:", self.server_combo)

        # ---- teamspeak server ----
        self.ts_combo = QComboBox()
        self.ts_combo.addItem("(keiner)", "")
        for i, s in enumerate(self._ts_servers):
            label = "%s  (%s:%s)" % (
                s.get("name", ""),
                s.get("host", ""),
                s.get("port", 9987),
            )
            self.ts_combo.addItem(label, i)
        form.addRow("TeamSpeak Server:", self.ts_combo)

        # ---- nickname ----
        self.nick_input = QLineEdit()
        self.nick_input.setPlaceholderText("leer = Standard-Benutzername")
        form.addRow("TS Nickname:", self.nick_input)

        # ---- voice plugin ----
        self.plugin_combo = QComboBox()
        self.plugin_combo.addItems(["none", "saltychat", "yaca"])
        idx = self.plugin_combo.findText(current_plugin or "saltychat")
        if idx >= 0:
            self.plugin_combo.setCurrentIndex(idx)
        form.addRow("Voice Plugin:", self.plugin_combo)

        layout.addLayout(form)

        hint = QLabel(
            "Beim Verbinden wird automatisch der gemappte TeamSpeak-Server mit "
            "dem passenden Nickname geoeffnet und das Voice Plugin gesetzt."
        )
        hint.setStyleSheet("color: #AAAAAA; font-size: 11px;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._preset_from_edit()

    def _preset_from_edit(self):
        """Fill the fields when an existing mapping is edited."""
        if not self._current:
            return
        ts = self._current.get("ts")
        if ts:
            host = ts.get("host", "")
            port = ts.get("port", 9987)
            for i in range(self.ts_combo.count()):
                data = self.ts_combo.itemData(i)
                if not isinstance(data, int):
                    continue
                s = self._ts_servers[data]
                if s.get("host") == host and s.get("port") == port:
                    self.ts_combo.setCurrentIndex(i)
                    break
        self.nick_input.setText(self._current.get("nickname") or "")

    def get_data(self):
        """Return (server, ts_index_or_None, nickname, plugin)."""
        server = self.server_combo.currentText().strip()
        idx = self.ts_combo.currentData()
        ts_index = idx if isinstance(idx, int) else None
        nickname = self.nick_input.text().strip()
        plugin = self.plugin_combo.currentText().strip()
        if not server:
            return None
        return server, ts_index, nickname, plugin
