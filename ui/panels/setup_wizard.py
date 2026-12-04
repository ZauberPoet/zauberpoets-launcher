#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup Wizard - First-run configuration dialog with 4 steps:
1. Game Mode (RedM / FiveM)
2. Sync (128 players, update channel)
3. Voice Plugin (None / SaltyChat / YaCA)
4. Branding (Title & Logo)
"""

from pathlib import Path
import sys
import os
import configparser

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QRadioButton, QButtonGroup, QCheckBox, QLineEdit, QFrame,
    QWidget, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt

BASE_DIR = Path(__file__).parent.parent.parent
PROJECT_ROOT = BASE_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(BASE_DIR))

from launcher_core import load_config, save_config, t, GAME_MODE_REDM, GAME_MODE_FIVEM


class SetupWizard(QDialog):
    """Modal setup wizard with 4 steps."""

    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        try:
            self.setWindowTitle(self.tr("setup_wizard_title", "Einrichtungs-Assistent"))
        except Exception:
            try:
                self.setWindowTitle("Einrichtungs-Assistent")
            except Exception:
                pass
        self.setModal(True)
        self.setMinimumSize(560, 440)
        self.resize(600, 480)

        self.config = config or load_config()
        self._step = 0
        self._steps_total = 4

        try:
            self.setup_ui()
        except Exception as e:
            # If UI construction fails, show a clear error instead of
            # crashing before the dialog is ever shown.
            try:
                QMessageBox.critical(
                    self,
                    "Fehler",
                    "Der Einrichtungs-Assistent konnte nicht initialisiert werden:\n"
                    + str(e),
                )
            except Exception:
                pass
            try:
                self.reject()
            except Exception:
                pass
            return

        try:
            self.load_step_data()
        except Exception as e:
            # If data loading fails, show a clear error and reject instead of
            # leaving a broken dialog on screen.
            try:
                QMessageBox.critical(
                    self,
                    "Fehler",
                    "Der Einrichtungs-Assistent konnte die Schritt-Daten nicht laden:\n"
                    + str(e),
                )
            except Exception:
                pass
            try:
                self.reject()
            except Exception:
                pass
            return
        self.update_navigation()

    def tr(self, key, default=""):
        try:
            return t(key, default)
        except Exception:
            return default

    # ---------- UI Setup ----------
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        # Step indicator
        self.step_indicator = QLabel()
        self.step_indicator.setObjectName("subtitleLabel")
        self.step_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.step_indicator)

        # Stacked widget for steps
        self.stack = QStackedWidget()
        self.stack.setFrameShape(QFrame.Shape.NoFrame)
        main_layout.addWidget(self.stack, stretch=1)

        # Step 0: Game Mode
        self.step_game_mode = self._create_step_game_mode()
        self.stack.addWidget(self.step_game_mode)

        # Step 1: Sync
        self.step_sync = self._create_step_sync()
        self.stack.addWidget(self.step_sync)

        # Step 2: Voice Plugin
        self.step_voice = self._create_step_voice()
        self.stack.addWidget(self.step_voice)

        # Step 3: Branding
        self.step_branding = self._create_step_branding()
        self.stack.addWidget(self.step_branding)

        # Navigation buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_back = QPushButton(self.tr("wizard_back", "Zur\u00fcck"))
        self.btn_back.setMinimumHeight(36)
        self.btn_back.clicked.connect(self.on_back)
        btn_layout.addWidget(self.btn_back)

        btn_layout.addStretch()

        self.btn_cancel = QPushButton(self.tr("wizard_cancel", "Abbrechen"))
        self.btn_cancel.setMinimumHeight(36)
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_next = QPushButton(self.tr("wizard_next", "Weiter"))
        self.btn_next.setObjectName("primaryBtn")
        self.btn_next.setMinimumHeight(36)
        self.btn_next.clicked.connect(self.on_next)
        btn_layout.addWidget(self.btn_next)

        main_layout.addLayout(btn_layout)

    # ---------- Step Factories ----------
    def _create_step_game_mode(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        title = QLabel(self.tr("step1_title", "Spielmodus w\u00e4hlen"))
        title.setObjectName("titleLabel")
        lay.addWidget(title)

        desc = QLabel(self.tr("step1_desc", "W\u00e4hle den Spielmodus, den du haupts\u00e4chlich spielst."))
        desc.setObjectName("subtitleLabel")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        self.rb_redm = QRadioButton(self.tr("game_mode_redm", "RedM (Red Dead Redemption 2)"))
        self.rb_fivem = QRadioButton(self.tr("game_mode_fivem", "FiveM (GTA V)"))

        self.game_mode_group = QButtonGroup(self)
        self.game_mode_group.addButton(self.rb_redm)
        self.game_mode_group.addButton(self.rb_fivem)

        lay.addWidget(self.rb_redm)
        lay.addWidget(self.rb_fivem)
        lay.addStretch()
        return w

    def _create_step_sync(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        title = QLabel(self.tr("step2_title", "Sync Einstellungen"))
        title.setObjectName("titleLabel")
        lay.addWidget(title)

        desc = QLabel(self.tr("step2_desc", "Aktiviere den 128-Spieler-Sync und w\u00e4hle den Update-Kanal."))
        desc.setObjectName("subtitleLabel")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        self.chk_sync = QCheckBox(self.tr("sync_128_players", "Sync: 128 Spieler aktivieren"))
        self.chk_sync.setChecked(bool(self.config.get("sync_enabled", True)))
        self.chk_sync.toggled.connect(self._on_sync_toggled)
        lay.addWidget(self.chk_sync)

        channel = str(self.config.get("update_channel") or "specific/feature/redm-physical-player-extension")
        self.lbl_update_channel = QLabel(self.tr("update_channel_label", "Update-Kanal: ") + channel)
        self.lbl_update_channel.setObjectName("subtitleLabel")
        self.lbl_update_channel.setWordWrap(True)
        lay.addWidget(self.lbl_update_channel)

        lay.addStretch()
        return w

    def _create_step_voice(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        title = QLabel(self.tr("step3_title", "Voice Plugin"))
        title.setObjectName("titleLabel")
        lay.addWidget(title)

        desc = QLabel(self.tr("step3_desc", "w\u00e4hle das Voice-Plugin f\u00fcr TeamSpeak."))
        desc.setObjectName("subtitleLabel")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        self.rb_voice_none = QRadioButton(self.tr("voice_none", "Keins"))
        self.rb_voice_salty = QRadioButton(self.tr("voice_saltychat", "SaltyChat"))
        self.rb_voice_yaca = QRadioButton(self.tr("voice_yaca", "YaCA"))

        self.voice_group = QButtonGroup(self)
        self.voice_group.addButton(self.rb_voice_none)
        self.voice_group.addButton(self.rb_voice_salty)
        self.voice_group.addButton(self.rb_voice_yaca)

        lay.addWidget(self.rb_voice_none)
        lay.addWidget(self.rb_voice_salty)
        lay.addWidget(self.rb_voice_yaca)
        lay.addStretch()
        return w

    def _create_step_branding(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        title = QLabel(self.tr("step4_title", "Branding"))
        title.setObjectName("titleLabel")
        lay.addWidget(title)

        desc = QLabel(self.tr("step4_desc", "Passe den Titel \u00fcber dem Lauflicht und das Logo an."))
        desc.setObjectName("subtitleLabel")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        title_label = QLabel(self.tr("branding_title_label", "Titel \u00fcber dem Lauflicht"))
        lay.addWidget(title_label)

        self.edt_brand_title = QLineEdit()
        self.edt_brand_title.setMinimumHeight(36)
        self.edt_brand_title.setPlaceholderText(self.tr("branding_title_placeholder", "ZAUBERPOETS LAUNCHER"))
        self.edt_brand_title.setText(str(self.config.get("branding_title") or "ZAUBERPOETS LAUNCHER"))
        lay.addWidget(self.edt_brand_title)

        logo_label = QLabel(self.tr("branding_logo_label", "Logo unter dem Titel (Pfad)"))
        lay.addWidget(logo_label)

        self.edt_brand_logo = QLineEdit()
        self.edt_brand_logo.setMinimumHeight(36)
        self.edt_brand_logo.setPlaceholderText(self.tr("branding_logo_placeholder", "z. B. C:/pfad/logo.png"))
        self.edt_brand_logo.setText(str(self.config.get("branding_logo") or ""))
        lay.addWidget(self.edt_brand_logo)

        lay.addStretch()
        return w

    # ---------- Data Loading ----------
    def load_step_data(self):
        # Game mode - default to RedM if missing or invalid
        game_mode = self.config.get("game_mode") or GAME_MODE_REDM
        self.rb_redm.setChecked(game_mode == GAME_MODE_REDM)
        self.rb_fivem.setChecked(game_mode == GAME_MODE_FIVEM)

        # Sync settings - boolean coercion and string default
        self.chk_sync.setChecked(bool(self.config.get("sync_enabled", True)))
        channel = self.config.get("update_channel") or "specific/feature/redm-physical-player-extension"
        self._sync_enabled = self.chk_sync.isChecked()
        self._update_channel = str(channel)
        self.lbl_update_channel.setText(self.tr("update_channel_label", "Update-Kanal: ") + str(channel))

        # Voice plugin map - ensure dict and default active to "none"
        vp_map = self.config.get("voice_plugin_map") or {}
        if not isinstance(vp_map, dict):
            vp_map = {}
        active = vp_map.get("active") or "none"
        self.rb_voice_none.setChecked(active == "none")
        self.rb_voice_salty.setChecked(active == "saltychat")
        self.rb_voice_yaca.setChecked(active == "yaca")

        # Branding - coerce to string, never pass None to setText()
        self.edt_brand_title.setText(str(self.config.get("branding_title") or "ZAUBERPOETS LAUNCHER"))
        self.edt_brand_logo.setText(str(self.config.get("branding_logo") or ""))

    # ---------- Navigation ----------
    def _on_sync_toggled(self, checked):
        if checked:
            channel = "specific/feature/redm-physical-player-extension"
        else:
            channel = "production"
        self._sync_enabled = checked
        self._update_channel = channel
        self.lbl_update_channel.setText(self.tr("update_channel_label", "Update-Kanal: ") + channel)

    def update_navigation(self):
        is_last = (self._step == self._steps_total - 1)
        is_first = (self._step == 0)

        self.btn_back.setVisible(not is_first)
        self.btn_back.setEnabled(not is_first)

        if is_last:
            self.btn_next.setText(self.tr("wizard_finish", "Fertig"))
        else:
            self.btn_next.setText(self.tr("wizard_next", "Weiter"))

        step_names = [
            self.tr("step1_title", "Spielmodus"),
            self.tr("step2_title", "Sync"),
            self.tr("step3_title", "Voice Plugin"),
            self.tr("step4_title", "Branding"),
        ]
        self.step_indicator.setText(
            self.tr("wizard_step_indicator", "Schritt {0} von {1}: {2}").format(
                self._step + 1, self._steps_total, step_names[self._step]
            )
        )

    def on_back(self):
        if self._step > 0:
            self._step -= 1
            self.stack.setCurrentIndex(self._step)
            self.update_navigation()

    def on_next(self):
        if self._step < self._steps_total - 1:
            if self.validate_current_step():
                self._step += 1
                self.stack.setCurrentIndex(self._step)
                self.update_navigation()
        else:
            self.finish_wizard()

    def validate_current_step(self):
        if self._step == 0:
            if not (self.rb_redm.isChecked() or self.rb_fivem.isChecked()):
                return False
        return True

    def finish_wizard(self):
        if not self.validate_current_step():
            return
        self.save_all()
        self.config["wizard_completed"] = True
        try:
            save_config(self.config)
        except Exception:
            pass
        # Apply the update channel (shows a modal confirmation) before
        # closing the dialog, so QMessageBox keeps a valid parent and
        # accept() is the very last call.
        try:
            if self.config.get("game_mode", GAME_MODE_REDM) == GAME_MODE_REDM:
                self._apply_update_channel()
        except Exception:
            pass
        self.accept()

    def save_all(self):
        if self.rb_redm.isChecked():
            self.config["game_mode"] = GAME_MODE_REDM
        elif self.rb_fivem.isChecked():
            self.config["game_mode"] = GAME_MODE_FIVEM

        self.config["sync_enabled"] = self.chk_sync.isChecked()
        self.config["update_channel"] = self._update_channel

        vp_map = self.config.get("voice_plugin_map") or {}
        if not isinstance(vp_map, dict):
            vp_map = {}
        if self.rb_voice_none.isChecked():
            vp_map["active"] = "none"
        elif self.rb_voice_salty.isChecked():
            vp_map["active"] = "saltychat"
        elif self.rb_voice_yaca.isChecked():
            vp_map["active"] = "yaca"
        self.config["voice_plugin_map"] = vp_map

        self.config["branding_title"] = self.edt_brand_title.text().strip() or "ZAUBERPOETS LAUNCHER"
        self.config["branding_logo"] = self.edt_brand_logo.text().strip()

        try:
            save_config(self.config)
        except Exception:
            pass

    def _apply_update_channel(self):
        try:
            citizenfx_ini = Path(os.environ.get("LOCALAPPDATA", "")) / "RedM" / "RedM.app" / "CitizenFX.ini"

            if not citizenfx_ini.exists():
                return

            config = configparser.ConfigParser()
            config.optionxform = str
            config.read(citizenfx_ini)

            if not config.has_section("Game"):
                config.add_section("Game")

            config.set("Game", "UpdateChannel", self._update_channel)

            with open(citizenfx_ini, "w") as f:
                config.write(f)
        except Exception:
            pass

        QMessageBox.information(
            self,
            self.tr("Sync-Kanal geändert", "Sync-Kanal geändert"),
            self.tr(
                "update_channel_changed_msg",
                "Der Update-Kanal wurde geändert.\n\nRedM muss neu gestartet werden, damit die Änderung aktiv wird.",
            ),
        )

    @staticmethod
    def run_wizard(parent=None, config=None):
        try:
            dlg = SetupWizard(parent, config)
            return dlg.exec() == QDialog.DialogCode.Accepted
        except Exception:
            try:
                QMessageBox.critical(
                    parent,
                    "Fehler",
                    "Der Einrichtungs-Assistent konnte nicht geöffnet werden.",
                )
            except Exception:
                pass
            return False


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    ok = SetupWizard.run_wizard()
    print("Wizard completed:", ok)
