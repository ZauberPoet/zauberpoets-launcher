#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Log Panel - Shows launcher log output (full feature parity with tkinter variant)
"""

import json
import os
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QPlainTextEdit, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QTextOption
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class _LogBridge(QObject):
    """Qt-side bridge so background threads can append log lines."""
    line = pyqtSignal(str)


class LogPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.bridge = _LogBridge()
        self.bridge.line.connect(self.append_line)
        self.setup_ui()
        self._hook_launcher_core()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        header.addStretch()

        self.copy_btn = QPushButton("📋 Kopieren")
        self.copy_btn.clicked.connect(self.copy_log)
        header.addWidget(self.copy_btn)

        self.clear_btn = QPushButton("🗑️ Leeren")
        self.clear_btn.clicked.connect(self.clear_log)
        header.addWidget(self.clear_btn)

        self.bug_report_btn = QPushButton("🐛 Bug melden")
        self.bug_report_btn.clicked.connect(self.report_bug)
        header.addWidget(self.bug_report_btn)

        layout.addLayout(header)

        # Log output
        self.log_text = QPlainTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumBlockCount(2000)
        self.log_text.setWordWrapMode(QTextOption.WrapMode.WordWrap)
        self.log_text.setMinimumHeight(360)
        self.log_text.setObjectName("logText")
        layout.addWidget(self.log_text)

        self.append_line("ZauberPoets Launcher Log bereit.")

    def _hook_launcher_core(self):
        """Route launcher_core log callbacks into this panel."""
        try:
            import launcher_core
            launcher_core.set_log_callback(self.emit_line)
        except Exception as e:
            self.append_line(f"Log-Hook Fehler: {e}")

    def emit_line(self, message):
        """Called from any thread (launcher_core log callback)."""
        self.bridge.line.emit(str(message))

    def append_line(self, message):
        self.log_text.appendPlainText(message)
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def copy_log(self):
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.log_text.toPlainText())
        self.copy_btn.setText("✓ Kopiert")
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(1500, lambda: self.copy_btn.setText("📋 Kopieren"))

    def apply_font(self, font_dict):
        """Apply the user's typography to the log body.

        Uses a stylesheet rather than setFont(): the global QPlainTextEdit rule
        sets font-family/font-size, and a stylesheet wins over setFont() in Qt.
        """
        try:
            from ..fonts import resolve_family, scaled
            fam = resolve_family((font_dict or {}).get("family"))
            size = max(10, scaled(font_dict)(12))
            self.log_text.setStyleSheet(
                "QPlainTextEdit#logText { font-family: \"%s\", \"Consolas\", monospace; "
                "font-size: %dpx; }" % (fam, size)
            )
        except Exception:
            pass

    def clear_log(self):
        self.log_text.clear()
        self.append_line("Log geleert.")

    def report_bug(self):
        """Gather diagnostics, save a JSON bundle and open the GitHub issue page."""
        log_text = self.log_text.toPlainText()

        try:
            try:
                from launcher_core import get_system_info
            except ImportError:
                from launcher_core_extra import get_system_info
            from launcher_core import load_config
        except Exception as e:
            QMessageBox.warning(
                self,
                "Bug-Report",
                "launcher_core import failed:\n" + str(e),
            )
            return
        try:
            system_info = get_system_info()
        except Exception as e:
            system_info = {"error": str(e)}
        try:
            config = load_config()
        except Exception as e:
            config = {"error": str(e)}

        sensitive = ("password", "token", "secret", "key", "credential")
        sanitized_config = {
            k: v for k, v in dict(config or {}).items()
            if not any(s in str(k).lower() for s in sensitive)
        }

        now = datetime.now()
        timestamp = now.isoformat()
        file_stamp = now.strftime("%Y%m%d_%H%M%S")

        bundle = {
            "timestamp": timestamp,
            "launcher_version": "2.0",
            "system": system_info,
            "config": sanitized_config,
            "log": log_text,
        }

        desktop = Path(os.path.expanduser("~/Desktop"))
        filename = f"ZauberPoets_BugReport_{file_stamp}.json"
        filepath = desktop / filename
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(bundle, f, indent=2, ensure_ascii=False)
            saved_msg = f"Bundle gespeichert: {filepath}"
        except Exception as e:
            saved_msg = f"Bundle konnte nicht gespeichert werden: {e}"

        os_summary = "{} {} ({})".format(
            system_info.get("os", "unbekannt"),
            system_info.get("os_version", ""),
            system_info.get("architecture", "unbekannt"),
        ).strip()
        body = (
            "Diagnose-Bundle: {name}\n\n"
            "System: {sys}\n"
            "Launcher-Version: 2.0\n\n"
            "Bitte beschreibe hier das Problem und haenge ggf. das Bundle an."
        ).format(name=filename, sys=os_summary)
        url = (
            "https://github.com/ZauberPoet/zauberpoets-launcher/issues"
            "?body=" + quote(body, safe="")
        )
        try:
            webbrowser.open(url)
            opened_msg = " GitHub-Issues-Seite geoeffnet."
        except Exception:
            opened_msg = ""

        try:
            QMessageBox.information(
                self,
                "Bug-Report",
                f"{saved_msg}.{opened_msg}".strip(),
            )
        except Exception:
            pass

    # ---------- i18n ----------
    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def retranslate(self):
        self.copy_btn.setText(self.tr("kopieren", "Kopieren"))
        self.clear_btn.setText(self.tr("leeren", "Leeren"))
        self.bug_report_btn.setText(self.tr("bug_melden", "Bug melden"))
