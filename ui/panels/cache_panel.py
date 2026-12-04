#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cache Panel - Cache management (full feature parity with tkinter variant)
Allows selecting specific cache folders to delete
"""

from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame,
                             QGroupBox, QCheckBox, QTableWidget,
                             QTableWidgetItem, QHeaderView,
                             QAbstractItemView, QMessageBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from ..tooltip import ToolTip
from launcher_core import (CACHE_PATH, CACHE_FOLDERS, get_cache_size,
                           get_folder_size, format_size, scan_cache)
CACHE_PATH = Path(CACHE_PATH) if not isinstance(CACHE_PATH, Path) else CACHE_PATH
import shutil


class ClearCacheThread(QThread):
    progress = pyqtSignal(str)
    finished = pyqtSignal(int)

    def __init__(self, selected_folders):
        super().__init__()
        self.selected_folders = selected_folders

    def run(self):
        deleted_count = 0
        for folder_info in CACHE_FOLDERS:
            folder_id = folder_info['id']
            if folder_id not in self.selected_folders:
                continue
            folder_path = CACHE_PATH / folder_id
            if not folder_path.exists():
                continue
            try:
                size = get_folder_size(folder_path)
                shutil.rmtree(folder_path)
                deleted_count += 1
                self.progress.emit(f"✓ {folder_id}/ gelöscht ({format_size(size)})")
            except Exception as e:
                self.progress.emit(f"✗ Fehler: {folder_id} - {str(e)}")
        self.finished.emit(deleted_count)


class CachePanel(QWidget):
    def __init__(self):
        super().__init__()
        self.cache_folder_vars = {}
        self.setup_ui()
        self.load_cache_info()
        self.update_table()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)


        # Cache info
        info_group = QGroupBox("Info")
        info_layout = QHBoxLayout(info_group)

        self.total_size_label = QLabel("Gesamtgröße: Berechne...")
        info_layout.addWidget(self.total_size_label)

        info_layout.addStretch()

        self.rescan_btn = QPushButton("🔄 Neu scannen")
        self.rescan_btn.clicked.connect(self.rescan_cache)
        ToolTip(self.rescan_btn, "rescan_paths", "Cache-Pfade neu scannen")
        info_layout.addWidget(self.rescan_btn)

        layout.addWidget(info_group)

        # Folder selection
        folder_group = QGroupBox("Ordner auswählen")
        folder_layout = QVBoxLayout(folder_group)

        self.select_all_chk = QCheckBox("Alle auswählen")
        self.select_all_chk.stateChanged.connect(self.toggle_all_folders)
        ToolTip(self.select_all_chk, "cache_toggle", "Alle Cache-Ordner auswählen/abwählen")
        folder_layout.addWidget(self.select_all_chk)

        self.folder_checkboxes = {}
        for folder_info in CACHE_FOLDERS:
            folder_id = folder_info['id']
            folder_name = folder_info.get('name', folder_id)
            chk = QCheckBox(f"{folder_name} ({folder_id})")
            chk.stateChanged.connect(self.update_selected_folders)
            self.cache_folder_vars[folder_id] = chk
            folder_layout.addWidget(chk)

        layout.addWidget(folder_group)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Ordner", "Größe", "Vorhanden", "Aktion"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(200)
        layout.addWidget(self.table)

        # Buttons
        btn_layout = QHBoxLayout()

        self.clear_selected_btn = QPushButton("Ausgewählte löschen")
        self.clear_selected_btn.setObjectName("primaryBtn")
        self.clear_selected_btn.setMinimumHeight(40)
        self.clear_selected_btn.clicked.connect(self.clear_selected)
        ToolTip(self.clear_selected_btn, "clear_cache", "Ausgewählte Cache-Ordner löschen")
        btn_layout.addWidget(self.clear_selected_btn)

        self.clear_all_btn = QPushButton("Alles löschen")
        self.clear_all_btn.setMinimumHeight(40)
        self.clear_all_btn.setStyleSheet("background-color: #e74c3c;")
        self.clear_all_btn.clicked.connect(self.clear_all)
        ToolTip(self.clear_all_btn, "clear_cache", "Alle Cache-Ordner löschen")
        btn_layout.addWidget(self.clear_all_btn)

        btn_layout.addStretch()

        self.status_label = QLabel("")
        btn_layout.addWidget(self.status_label)

        layout.addLayout(btn_layout)

    def load_cache_info(self):
        try:
            if CACHE_PATH.exists():
                size = get_cache_size(CACHE_PATH)
                self.total_size_label.setText(f"Gesamtgröße: {format_size(size)}")
            else:
                self.total_size_label.setText("Gesamtgröße: Cache nicht gefunden")
        except Exception:
            self.total_size_label.setText("Gesamtgröße: Fehler")

    def update_table(self):
        self.table.setRowCount(len(CACHE_FOLDERS))
        for row, folder_info in enumerate(CACHE_FOLDERS):
            folder_id = folder_info['id']
            folder_name = folder_info.get('name', folder_id)
            folder_path = CACHE_PATH / folder_id

            self.table.setItem(row, 0, QTableWidgetItem(folder_name))

            exists = folder_path.exists()
            size = get_folder_size(folder_path) if exists else 0
            self.table.setItem(row, 1, QTableWidgetItem(format_size(size)))

            status_item = QTableWidgetItem("Ja" if exists else "Nein")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 2, status_item)

            btn = QPushButton("Löschen")
            btn.clicked.connect(lambda checked, fid=folder_id: self.delete_folder(fid))
            self.table.setCellWidget(row, 3, btn)

    def toggle_all_folders(self, state):
        checked = state == 2
        for chk in self.cache_folder_vars.values():
            chk.setChecked(checked)

    def update_selected_folders(self):
        pass

    def get_selected_folders(self):
        return [fid for fid, chk in self.cache_folder_vars.items() if chk.isChecked()]

    def delete_folder(self, folder_id):
        reply = QMessageBox.question(self, "Löschen", f"Ordner '{folder_id}' wirklich löschen?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                folder_path = CACHE_PATH / folder_id
                if folder_path.exists():
                    shutil.rmtree(folder_path)
                self.status_label.setText(f"✓ {folder_id} gelöscht")
                self.load_cache_info()
                self.update_table()
            except Exception as e:
                QMessageBox.critical(self, "Fehler", f"Fehler beim Löschen: {e}")

    def clear_selected(self):
        selected = self.get_selected_folders()
        if not selected:
            QMessageBox.warning(self, "Fehler", "Keine Ordner ausgewählt")
            return

        self.clear_selected_btn.setText("Lösche...")
        self.clear_selected_btn.setEnabled(False)
        self.clear_all_btn.setEnabled(False)

        self.thread = ClearCacheThread(selected)
        self.thread.progress.connect(self.status_label.setText)
        self.thread.finished.connect(self.on_clear_finished)
        self.thread.start()

    def clear_all(self):
        self.select_all_chk.setChecked(True)
        self.clear_selected()

    def on_clear_finished(self, count):
        self.clear_selected_btn.setText("Ausgewählte löschen")
        self.clear_selected_btn.setEnabled(True)
        self.clear_all_btn.setEnabled(True)
        QMessageBox.information(self, "Fertig", f"{count} Ordner gelöscht!")
        self.load_cache_info()
        self.update_table()

    def rescan_cache(self):
        self.load_cache_info()
        self.update_table()
        self.rescan_btn.setText("✓ Gescannt")
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(2000, lambda: self.rescan_btn.setText("🔄 Neu scannen"))


    # ---------- i18n ----------
    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def retranslate(self):
        self.rescan_btn.setText(self.tr("neu_scannen", "Neu scannen"))
        self.clear_selected_btn.setText(self.tr("ausgewaehlte_loeschen", "Ausgewaehlte loeschen"))
        self.clear_all_btn.setText(self.tr("alles_loeschen", "Alles loeschen"))
        self.select_all_chk.setText(self.tr("alle", "Alle auswaehlen"))
        self.load_cache_info()
