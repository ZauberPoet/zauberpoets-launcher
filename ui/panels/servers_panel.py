#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servers Panel - Server browser and management (full feature parity with tkinter variant)
"""

from pathlib import Path
import threading
from ..tooltip import ToolTip
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame, QLineEdit,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QComboBox, QCheckBox, QAbstractItemView,
                             QMessageBox, QMenu, QDialog, QDialogButtonBox,
                             QFormLayout, QSpinBox)
from PyQt6.QtCore import Qt, QSize, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QCursor, QColor
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from launcher_core import (load_config, save_config, test_tcp_port,
                           GAME_MODE_REDM, GAME_MODE_FIVEM)


class AddServerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Server hinzufügen")
        self.setMinimumWidth(420)
        self.setStyleSheet("background-color: #303030; color: #FFFFFF;")
        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Dundee Development RP")
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("185.45.149.40")
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.setValue(30120)
        self.game_combo = QComboBox()
        self.game_combo.addItems([GAME_MODE_REDM, GAME_MODE_FIVEM])

        layout.addRow("Name:", self.name_input)
        layout.addRow("Host:", self.host_input)
        layout.addRow("Port:", self.port_input)
        layout.addRow("Game:", self.game_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self):
        return (self.name_input.text().strip(),
                self.host_input.text().strip(),
                self.port_input.value(),
                self.game_combo.currentText())


class ServersPanel(QWidget):
    server_selected = pyqtSignal(dict)  # selected server dict
    _search_done_sig = pyqtSignal(list, object)  # results, error - thread safe
    _status_sig = pyqtSignal(int, str)          # row, STATUS text

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.servers = self.config.get('servers', [
            {'name': 'Dundee Development RP', 'host': '185.45.149.40',
             'port': 30120, 'info_port': 40120, 'max_players': 64}
        ])
        self.all_servers = list(self.servers)
        self._search_done_sig.connect(self._search_done)
        self._status_sig.connect(self._set_status_cell)
        self.setup_ui()
        self.update_table()
        self._status_timer = QTimer(self)
        self._status_timer.setInterval(15000)
        self._status_timer.timeout.connect(self.refresh_statuses)
        self._status_timer.start()
        self.refresh_statuses()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Servernamen suchen...")
        ToolTip(self.search_box, "server_search", "Server in der Live-Liste suchen")
        self.search_box.setMinimumWidth(280)
        self.search_box.setMinimumHeight(34)
        self.search_box.returnPressed.connect(self.search_live)
        header_layout.addWidget(self.search_box)

        self.search_btn = QPushButton("🔎 Finden")
        self.search_btn.setMinimumHeight(34)
        self.search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_btn.clicked.connect(self.search_live)
        ToolTip(self.search_btn, "server_search", "Live nach FiveM/RedM Servern suchen")
        header_layout.addWidget(self.search_btn)

        self.game_filter = QComboBox()
        self.game_filter.addItems(["RedM", "FiveM"])
        self.game_filter.setMinimumHeight(34)
        header_layout.addWidget(self.game_filter)

        header_layout.addStretch()

        add_btn = QPushButton("➕ Server hinzufügen")
        add_btn.setMinimumHeight(34)
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_server)
        ToolTip(add_btn, "add_server", "Server manuell hinzufügen")
        header_layout.addWidget(add_btn)

        layout.addLayout(header_layout)

        # Server table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.update_headers()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(320)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.cellDoubleClicked.connect(lambda row, col: self.connect_to_server(row))
        layout.addWidget(self.table)

        # Bottom controls
        bottom_layout = QHBoxLayout()

        self.connect_btn = QPushButton("🎮 Verbinden")
        self.connect_btn.setMinimumHeight(38)
        self.connect_btn.setObjectName("primaryBtn")
        self.connect_btn.clicked.connect(self.connect_selected)
        ToolTip(self.connect_btn, "connect_now", "Direkt zum gewählten Server verbinden")
        bottom_layout.addWidget(self.connect_btn)

        self.test_btn = QPushButton("🔌 Test")
        self.test_btn.setMinimumHeight(38)
        self.test_btn.clicked.connect(self.test_selected)
        ToolTip(self.test_btn, "test_connection", "Verbindung zum Server testen")
        bottom_layout.addWidget(self.test_btn)

        self.fav_btn = QPushButton("⭐ Favorit")
        self.fav_btn.setMinimumHeight(38)
        self.fav_btn.clicked.connect(self.toggle_favorite)
        ToolTip(self.fav_btn, "favorite_server", "Server als Favorit markieren")
        bottom_layout.addWidget(self.fav_btn)

        refresh_btn = QPushButton("🔄 Aktualisieren")
        refresh_btn.setMinimumHeight(38)
        refresh_btn.clicked.connect(self.refresh_servers)
        ToolTip(refresh_btn, "refresh_cache", "Serverliste neu laden")
        bottom_layout.addWidget(refresh_btn)

        bottom_layout.addStretch()

        self.status_label = QLabel("0 Server")
        bottom_layout.addWidget(self.status_label)

        layout.addLayout(bottom_layout)

    # ---------- i18n ----------
    def tr(self, key, default=""):
        from launcher_core import t
        return t(key, default)

    def _set_status_cell(self, row, text):
        """Fill in the Status cell (called on the GUI thread)."""
        if not (0 <= row < self.table.rowCount()):
            return
        item = self.table.item(row, 4)
        if item is None:
            item = QTableWidgetItem()
            self.table.setItem(row, 4, item)
        item.setText(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        low = text.upper()
        if "ONLINE" in low:
            item.setForeground(QColor("#2ecc71"))
        elif "OFFLINE" in low or "FEHLER" in low:
            item.setForeground(QColor("#e74c3c"))
        else:
            item.setForeground(QColor("#AAAAAA"))

    def refresh_statuses(self):
        """Ask every listed server for its status in one background thread.

        Live search results already carry a player count from the CFX stream,
        so they are marked ONLINE without another round trip.
        """
        if not self.servers:
            return
        snapshot = list(self.servers)

        def do():
            for row, srv in enumerate(snapshot):
                if srv.get("_live"):
                    clients = srv.get("clients")
                    if clients is None:
                        self._status_sig.emit(row, "ONLINE")
                    else:
                        self._status_sig.emit(row, "ONLINE (%s)" % clients)
                    continue
                try:
                    from launcher_core import test_connection
                    info = test_connection(srv) or {}
                    if info.get("online"):
                        players = info.get("players", 0)
                        srv["clients"] = players
                        total = info.get("max_players") or srv.get("max_players") or 64
                        self._status_sig.emit(row, "ONLINE (%s/%s)" % (players, total))
                    else:
                        self._status_sig.emit(row, "OFFLINE")
                except Exception:
                    self._status_sig.emit(row, "OFFLINE")

        threading.Thread(target=do, daemon=True).start()

    def update_headers(self):
        self.table.setHorizontalHeaderLabels([
            "Name", "Host:Port", "Game", "Spieler", "Status", "Aktionen"
        ])

    def retranslate(self):
        self.update_headers()
        self.search_box.setPlaceholderText(self.tr("server_suchen", "Server suchen..."))
        self.connect_btn.setText(f"🎮 {self.tr('verbinden', 'Verbinden')}")
        self.test_btn.setText(f"🔌 {self.tr('test', 'Test')}")
        self.fav_btn.setText(f"⭐ {self.tr('favorit', 'Favorit')}")
        self.filter_servers()

    def update_table(self):
        self.table.setRowCount(len(self.servers))
        for row, srv in enumerate(self.servers):
            star = "⭐ " if srv.get('favorite') else ""
            self.table.setItem(row, 0, QTableWidgetItem(f"{star}{srv.get('name', '')}"))
            self.table.setItem(row, 1, QTableWidgetItem(f"{srv.get('host', '')}:{srv.get('port', 30120)}"))
            self.table.setItem(row, 2, QTableWidgetItem(srv.get('game_mode', 'redm')))
            clients = srv.get('clients')
            total = srv.get('max_players') or srv.get('max_clients') or 64
            shown = clients if clients is not None else 0
            self.table.setItem(row, 3, QTableWidgetItem(f"{shown}/{total}"))

            status_item = QTableWidgetItem("...")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setForeground(QColor("#AAAAAA"))
            self.table.setItem(row, 4, status_item)

            action_btn = QPushButton(
                self.tr("save", "Speichern") if srv.get('_live')
                else self.tr("verbinden", "Verbinden"))
            action_btn.setProperty("row", row)
            action_btn.clicked.connect(
                lambda checked, r=row: (
                    self.save_live_server(r) if self.servers[r].get('_live')
                    else self.connect_to_server(r)
                ))
            self.table.setCellWidget(row, 5, action_btn)

        self.status_label.setText(f"{len(self.servers)}")

    # ---------- live server search ----------
    def current_mode(self):
        return 'fivem' if self.game_filter.currentText() == 'FiveM' else 'redm'

    def search_live(self):
        """Search the live FiveM/RedM server list by name.

        Everything is read from the GUI *before* the worker starts: touching
        Qt widgets from a background thread is undefined behaviour and made
        this search silently return nothing.
        """
        query = self.search_box.text().strip()
        if not query:
            self.status_label.setText(self.tr("server_suchen", "Bitte einen Servernamen eingeben"))
            return

        mode = self.current_mode()
        limit = 60

        self.search_btn.setText("Suche...")
        self.search_btn.setEnabled(False)
        self.status_label.setText(f"Suche '{query}' in {self.game_filter.currentText()} ...")

        def do():
            results = []
            error = None
            try:
                from launcher_core import search_servers
                results = search_servers(query, mode, limit=limit) or []
            except Exception as e:
                error = str(e)
            finally:
                # a signal queues the call onto the main thread - QTimer
                # inside a worker thread never fires (no event loop there)
                self._search_done_sig.emit(results, error)

        threading.Thread(target=do, daemon=True).start()

    def _search_done(self, results, error=None):
        self.search_btn.setText(self.tr("server_suchen", "Finden"))
        self.search_btn.setEnabled(True)

        if error:
            self.status_label.setText(f"Suche fehlgeschlagen: {error}")
            return

        self.live_results = results
        self.servers = []
        for r in results:
            endpoint = r.get("endpoint", "")
            if not endpoint:
                continue
            # resolve actual host:port from 'connect' list (e.g. ['144.217.253.115:30120'])
            host = endpoint
            port = 30120
            conn_list = r.get("connect") or []
            if isinstance(conn_list, list) and conn_list and isinstance(conn_list[0], str) and ':' in conn_list[0]:
                h, p = str(conn_list[0]).rsplit(':', 1)
                try:
                    port = int(p)
                except ValueError:
                    pass
                host = h
            self.servers.append({
                "name": r.get("hostname") or endpoint,
                "host": host,
                "port": port,
                "clients": r.get("clients", 0),
                "max_players": r.get("max_clients", 64),
                "game_mode": self.current_mode(),
                "_live": True,
            })
        self.update_table()
        for row, srv in enumerate(self.servers):
            clients = srv.get("clients")
            if clients is not None:
                total = srv.get("max_players") or srv.get("max_clients") or 64
                self._set_status_cell(row, "ONLINE (%s)" % clients)
            else:
                self._set_status_cell(row, "ONLINE")

        if results:
            self.status_label.setText(f"{len(results)} Server gefunden - Doppelklick verbindet")
        else:
            self.status_label.setText("Keine Server mit diesem Namen gefunden")

    def save_live_server(self, row):
        """Add a search result to the permanent server list."""
        if not (0 <= row < len(self.servers)):
            return
        srv = self.servers[row]
        if not srv.get('_live'):
            return
        srv.pop('_live', None)
        if srv not in self.all_servers:
            self.all_servers.append(srv)
            self.config['servers'] = self.all_servers
            try:
                save_config(self.config)
            except Exception:
                pass
        self.update_table()
        self.status_label.setText(f"✓ {srv.get('name')} gespeichert")

    def filter_servers(self):
        search = self.search_box.text().strip().lower()
        game = self.game_filter.currentText()

        self.servers = []
        for s in self.all_servers:
            if search and search not in s.get('name', '').lower() and search not in s.get('host', '').lower():
                continue
            if game != "Alle" and s.get('game_mode', 'redm') != game.lower():
                continue
            self.servers.append(s)
        self.update_table()

    def refresh_servers(self):
        self.config = load_config()
        self.all_servers = self.config.get('servers', [])
        self.filter_servers()

    def get_selected_server(self):
        row = self.table.currentRow()
        if 0 <= row < len(self.servers):
            return self.servers[row]
        return None

    def connect_selected(self):
        server = self.get_selected_server()
        if not server:
            QMessageBox.warning(self, "Fehler", "Kein Server ausgewählt")
            return
        self.server_selected.emit(server)

    def test_selected(self):
        server = self.get_selected_server()
        if not server:
            QMessageBox.warning(self, "Fehler", "Kein Server ausgewählt")
            return
        self.test_btn.setText("Teste...")
        self.test_btn.setEnabled(False)

        import threading
        def check():
            try:
                ok = test_tcp_port(server.get('host', ''), int(server.get('port', 30120)))
                msg = f"✓ {server['host']}:{server['port']} ist erreichbar" if ok else f"✗ {server['host']}:{server['port']} ist NICHT erreichbar"
                self.test_btn.setText("🔌 Test")
                self.test_btn.setEnabled(True)
                QTimer.singleShot(0, lambda: QMessageBox.information(self, "Test", msg))
            except Exception as e:
                self.test_btn.setText("🔌 Test")
                self.test_btn.setEnabled(True)
                QTimer.singleShot(0, lambda: QMessageBox.critical(self, "Testfehler", str(e)))

        threading.Thread(target=check, daemon=True).start()

    def toggle_favorite(self):
        server = self.get_selected_server()
        if not server:
            return
        server['favorite'] = not server.get('favorite', False)
        self.config['servers'] = self.all_servers
        save_config(self.config)
        self.filter_servers()

    def add_server(self):
        dialog = AddServerDialog(self)
        if dialog.exec():
            name, host, port, game = dialog.get_data()
            if name and host:
                server = {
                    'name': name, 'host': host, 'port': port,
                    'info_port': port + 10000, 'max_players': 64,
                    'game_mode': game
                }
                if server not in self.all_servers:
                    self.all_servers.append(server)
                    self.config['servers'] = self.all_servers
                    save_config(self.config)
                    self.filter_servers()

    def show_context_menu(self, pos):
        item = self.table.itemAt(pos)
        if not item:
            return
        row = item.row()
        if not (0 <= row < len(self.servers)):
            return

        menu = QMenu(self)
        menu.setStyleSheet("background-color: #303030; color: #FFFFFF;")
        connect_action = menu.addAction("Verbinden")
        test_action = menu.addAction("Testen")
        fav_action = menu.addAction("Favorit umschalten")
        menu.addSeparator()
        remove_action = menu.addAction("Entfernen")

        action = menu.exec(QCursor.pos())
        if action == connect_action:
            self.connect_to_server(row)
        elif action == test_action:
            self.table.setCurrentCell(row, 0)
            self.test_selected()
        elif action == fav_action:
            self.table.setCurrentCell(row, 0)
            self.toggle_favorite()
        elif action == remove_action:
            server = self.servers[row]
            if server in self.all_servers:
                self.all_servers.remove(server)
                self.config['servers'] = self.all_servers
                save_config(self.config)
                self.filter_servers()

    def connect_to_server(self, row):
        if 0 <= row < len(self.servers):
            self.server_selected.emit(self.servers[row])
