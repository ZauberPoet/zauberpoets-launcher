#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Installation section - manual component installation.

Mirrors the simple button list of the original launcher: every button installs
one component. Components that are already present are skipped by the core
(see launcher_core.install_*), so pressing a button twice is harmless.

Auto-install toggles live in the Optionen section, not here - that used to be
the reason for the confusing duplicated settings.
"""

from pathlib import Path
import threading
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QGroupBox, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from ..tooltip import ToolTip
from launcher_core import (load_config, save_config, find_redm, find_fivem,
                           find_teamspeak, find_steam,
                           install_redm, install_fivem, install_teamspeak_only,
                           install_saltychat_only, install_yaca_only,
                           is_steam_running)

# (key, button label, tooltip language key)
COMPONENTS = [
    ("redm", "RedM installieren", "install_redm"),
    ("fivem", "FiveM installieren", None),
    ("ts", "TeamSpeak installieren", "install_teamspeak"),
    ("saltychat", "SaltyChat installieren", "install_saltychat"),
    ("yaca", "YaCA installieren", "install_yaca"),
]


class InstallPanel(QWidget):
    # signals let the worker threads hand results back to the GUI thread
    _install_done_sig = pyqtSignal(str, bool, str)
    _state_sig = pyqtSignal()
    _status_sig = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self._install_done_sig.connect(self._install_finished)
        self._state_sig.connect(self._refresh_state_impl)
        self._status_sig.connect(self.set_status)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.manual_group = QGroupBox("Manuelle Installation")
        ml = QVBoxLayout(self.manual_group)

        self.install_buttons = {}
        for which, label, tip_key in COMPONENTS:
            btn = QPushButton(label)
            btn.setMinimumHeight(38)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, w=which: self.install_component(w))
            if tip_key:
                ToolTip(btn, tip_key)
            else:
                ToolTip(btn, "FiveM herunterladen und installieren")
            ml.addWidget(btn)
            self.install_buttons[which] = btn

        self.steam_btn = QPushButton("Steam suchen")
        self.steam_btn.setMinimumHeight(38)
        self.steam_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.steam_btn.clicked.connect(self.find_steam)
        ToolTip(self.steam_btn, "Steam-Installation suchen")
        ml.addWidget(self.steam_btn)

        layout.addWidget(self.manual_group)

        # ---- current state ----
        self.state_group = QGroupBox("Status")
        sl = QVBoxLayout(self.state_group)
        self.state_labels = {}
        for key, label in (("redm", "RedM"), ("fivem", "FiveM"),
                           ("ts", "TeamSpeak"), ("steam", "Steam")):
            lbl = QLabel(label + ": ...")
            lbl.setObjectName("subtitleLabel")
            sl.addWidget(lbl)
            self.state_labels[key] = lbl
        layout.addWidget(self.state_group)

        bottom = QHBoxLayout()
        self.status_label = QLabel("")
        self.status_label.setObjectName("subtitleLabel")
        bottom.addWidget(self.status_label)
        bottom.addStretch()

        self.rescan_btn = QPushButton("Neu scannen")
        self.rescan_btn.setMinimumHeight(34)
        self.rescan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rescan_btn.clicked.connect(self.refresh_state)
        ToolTip(self.rescan_btn, "rescan_paths")
        bottom.addWidget(self.rescan_btn)
        layout.addLayout(bottom)

        layout.addStretch()
        self.refresh_state()

    # ---------------- helpers ----------------
    def set_status(self, text):
        self.status_label.setText(text)
        QTimer.singleShot(5000, lambda: (
            self.status_label.setText("") if self.status_label.text() == text else None))

    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def refresh_state(self):
        """Show which components are already installed (thread-safe via signal)."""
        self.rescan_btn.setEnabled(False)
        self._state_sig.emit()
        self.rescan_btn.setEnabled(True)

    def _refresh_state_impl(self):
        checks = (
            ("redm", "RedM", find_redm()),
            ("fivem", "FiveM", find_fivem()),
            ("ts", "TeamSpeak", find_teamspeak()),
            ("steam", "Steam", find_steam()),
        )
        for key, label, path in checks:
            lbl = self.state_labels.get(key)
            if lbl is None:
                continue
            if path:
                lbl.setText(label + ": installiert")
            else:
                lbl.setText(label + ": fehlt")

    def find_steam(self):
        self.set_status("Suche Steam ...")

        def do():
            found = None
            try:
                found = find_steam()
            except Exception:
                found = None
            msg = ("Steam gefunden: " + str(found)) if found else "Steam nicht gefunden"
            self._status_sig.emit(msg)

        threading.Thread(target=do, daemon=True).start()

    def install_component(self, which):
        btn = self.install_buttons.get(which)
        if btn is not None:
            btn.setText("Installiere ...")
            btn.setEnabled(False)

        def do():
            ok = False
            msg = "Fertig"
            try:
                if which == "redm":
                    ok = install_redm()
                elif which == "fivem":
                    ok = install_fivem()
                elif which == "ts":
                    ok = install_teamspeak_only()
                elif which == "saltychat":
                    ok = install_saltychat_only(find_teamspeak())
                elif which == "yaca":
                    ok = install_yaca_only(find_teamspeak())
            except Exception as e:
                ok = False
                msg = str(e)
            self._install_done_sig.emit(which, ok, msg)

        threading.Thread(target=do, daemon=True).start()

    def _install_finished(self, which, ok, msg):
        btn = self.install_buttons.get(which)
        if btn is not None:
            default = next((label for k, label, _t in COMPONENTS if k == which), which)
            btn.setText(self.tr("install_" + which, default))
            btn.setEnabled(True)
        state = "fertig" if ok else "fehlgeschlagen"
        self.set_status("%s: %s (%s)" % (which, state, msg))
        self.refresh_state()

    def retranslate(self):
        for which, label, tip_key in COMPONENTS:
            btn = self.install_buttons.get(which)
            if btn is not None:
                btn.setText(self.tr("install_" + which, label))
        self.steam_btn.setText(self.tr("find_steam", "Steam suchen"))
        self.rescan_btn.setText(self.tr("rescan", "Neu scannen"))
        self.manual_group.setTitle(self.tr("manuelle_installation", "Manuelle Installation"))
        self.state_group.setTitle(self.tr("status", "Status"))
        self.refresh_state()
