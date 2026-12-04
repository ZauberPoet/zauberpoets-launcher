#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
About Panel - About dialog with credits and version info
"""

from pathlib import Path

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFontDatabase, QPixmap

BASE_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = BASE_DIR.parent.parent


class AboutPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # App icon/logo
        icon_label = QLabel()
        pixmap = QPixmap(str(PROJECT_ROOT / "resources" / "icons" / "launcher_icon.png"))
        if not pixmap.isNull():
            icon_label.setPixmap(pixmap.scaled(128, 128, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            icon_label.setText("🎮")
            icon_label.setStyleSheet("font-size: 128px; text-align: center;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # App name
        name_label = QLabel("ZauberPoets Launcher")
        name_label.setObjectName("titleLabel")
        name_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #FFFFFF; margin-bottom: 4px;")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_label)
        
        # Version
        version_label = QLabel("v1.0.0")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("font-size: 14px; color: #BBBBBB; margin-bottom: 24px;")
        layout.addWidget(version_label)
        
        # Description
        desc = QLabel("A modern, unified launcher for FiveM and RedM\n"
                      "with Mica/Acrylic styling and all features from existing variants")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("font-size: 13px; color: #B0B0B2; line-height: 1.5; margin-bottom: 32px;")
        layout.addWidget(desc)
        
        # Features
        features = [
            "• Unified import system for all launcher variants",
            "• Windows 11 Mica / Windows 10 Acrylic styling",
            "• Animated particle background",
            "• YaCA Voice integration with auto-reconnect",
            "• Server browser and favorites",
            "• Cache management tools",
            "• Photo capture support (micks magic photos)",
            "• CEF/Web window support",
        ]
        
        for feat in features:
            feat_label = QLabel(feat)
            feat_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            feat_label.setStyleSheet("font-size: 12px; color: #888888; margin: 2px 0;")
            layout.addWidget(feat_label)
        
        # Credits
        credits = QLabel("Built with PyQt6 | ZauberPoets Studio")
        credits.setAlignment(Qt.AlignmentFlag.AlignCenter)
        credits.setStyleSheet("font-size: 11px; color: #666666; margin-top: 32px;")
        layout.addWidget(credits)
        
        # OK button
        ok_btn = QPushButton("OK")
        ok_btn.setObjectName("primaryBtn")
        ok_btn.clicked.connect(self.close)
        ok_btn.setFixedHeight(36)
        layout.addWidget(ok_btn, 0, Qt.AlignmentFlag.AlignRight)
    
    def closeEvent(self, event):
        # Minimal close - panel stays but hides
        event.accept()


    # ---------- i18n ----------
    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def retranslate(self):
        pass
