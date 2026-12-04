#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main Window - ZauberPoets Criminal Community Launcher

Layout follows the original launcher: two columns of vertically stacked,
collapsible panels with the K.I.T.T. scanner directly under the header.
Rendering uses the modern Windows 11 style (dark surfaces, accent colour,
Mica/Dark-Mode hints) - all colours user configurable.
"""

from pathlib import Path
import os
import threading

BASE_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = BASE_DIR.parent

try:
    from PyQt6.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QFrame, QSizePolicy, QMessageBox, QScrollArea
    )
    from PyQt6.QtCore import Qt, QTimer, pyqtSignal
    from PyQt6.QtGui import QIcon
    PYQT_VERSION = 6
except ImportError:
    from PyQt5.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QFrame, QSizePolicy, QMessageBox, QScrollArea
    )
    from PyQt5.QtCore import Qt, QTimer, pyqtSignal
    from PyQt5.QtGui import QIcon
    PYQT_VERSION = 5

from . import style
from . import fonts as font_mod
from .tooltip import ToolTip
from .kitt_scanner import KittScanner
from .panels import (
    HomePanel, ServersPanel, VoicePanel, CachePanel,
    SettingsPanel, AboutPanel, InstallPanel, LogPanel
)

import sys
sys.path.insert(0, str(BASE_DIR.parent))
sys.path.insert(0, str(PROJECT_ROOT))
from launcher_core import (
    load_config, save_config, clear_cache, start_redm, start_fivem,
    direct_connect_to_server, find_redm, find_fivem,
    GAME_MODE_REDM, GAME_MODE_FIVEM,
    resolve_sync_for_server, set_last_server, DEFAULT_SYNC_CONFIG
)

APP_VERSION_TEXT = "ZAUBERPOETS CRIMINAL COMMUNITY LAUNCHER RELEASE V2!"


class MainWindow(QMainWindow):
    colors_changed = pyqtSignal(dict)
    language_changed = pyqtSignal(str)
    _mapping_status_sig = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZauberPoets Launcher")
        self.setMinimumSize(900, 200)
        self.resize(1320, 860)
        self.setWindowIcon(QIcon(str(BASE_DIR / "resources" / "icons" / "launcher_icon.ico")))

        self.config = load_config()
        self.colors = style.load_colors(self.config)
        self.fonts = style.load_fonts(self.config)
        self._game_mode = self.config.get('game_mode', GAME_MODE_REDM)
        self.concealed = False
        self._expanded_height = 860

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.setup_header()
        self.setup_body()
        self.setup_connections()
        self.setup_tray()
        self.apply_icon()
        self._ensure_shortcut()

        self.apply_windows_enhancements()
        self.brand_title.setText(self.config.get('branding_title', 'ZAUBERPOETS LAUNCHER'))
        self._seed_default_logo()
        self._load_branding_logo()
        self.apply_colors(self.colors)
        self.apply_language(self.config.get('language', 'de'))

        # First-run: show the setup wizard once the window is visible.
        if not self.config.get("wizard_completed", False):
            QTimer.singleShot(500, self._maybe_show_setup_wizard)

    # ---------------- Setup wizard ----------------
    def _maybe_show_setup_wizard(self):
        """Launch the first-run setup wizard and re-apply the config."""
        try:
            from .panels.setup_wizard import SetupWizard
        except Exception:
            return
        try:
            completed = SetupWizard.run_wizard(self, self.config)
        except Exception:
            return
        if not completed:
            return
        self.config = load_config()
        self.colors = style.load_colors(self.config)
        self.fonts = style.load_fonts(self.config)
        self._game_mode = self.config.get('game_mode', GAME_MODE_REDM)
        self.brand_title.setText(self.config.get('branding_title', 'ZAUBERPOETS LAUNCHER'))
        self._seed_default_logo()
        self._load_branding_logo()
        self.apply_colors(self.colors)
        self.apply_fonts(self.fonts)
        self.apply_language(self.config.get('language', 'de'))
        try:
            self.settings_panel.load_settings()
        except Exception:
            pass
        self.update_status("Einrichtung abgeschlossen", 4000)

    # ---------------- Header ----------------
    def setup_header(self):
        self.header = QFrame()
        self.header.setObjectName("header")
        self.header.setFixedHeight(48)
        hl = QHBoxLayout(self.header)
        hl.setContentsMargins(20, 0, 20, 0)
        hl.setSpacing(12)

        self.app_title = QLabel("")
        self.app_title.setObjectName("titleLabel")
        hl.addWidget(self.app_title)
        hl.addStretch()

        self.conceal_btn = QPushButton("Launcher verschleiern!")
        self.conceal_btn.setObjectName("concealBtn")
        self.conceal_btn.setMinimumHeight(34)
        self.conceal_btn.clicked.connect(self.toggle_conceal)
        ToolTip(self.conceal_btn, "conceal")
        hl.addWidget(self.conceal_btn)

        self.main_layout.addWidget(self.header)

        # ---- branding block: custom title, custom logo, then the K.I.T.T. light ----
        self.brand_wrap = QFrame()
        self.brand_wrap.setObjectName("header")
        bw = QVBoxLayout(self.brand_wrap)
        bw.setContentsMargins(16, 8, 16, 4)
        bw.setSpacing(2)

        self.brand_title = QLabel("ZAUBERPOETS LAUNCHER")
        self.brand_title.setObjectName("brandTitle")
        self.brand_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bw.addWidget(self.brand_title)

        self.brand_logo = QLabel()
        self.brand_logo.setObjectName("brandLogo")
        self.brand_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.brand_logo.setMaximumHeight(92)
        bw.addWidget(self.brand_logo)

        self.main_layout.addWidget(self.brand_wrap)

        # K.I.T.T. scanner strip, inline right below the branding block
        self.kitt_wrap = QFrame()
        self.kitt_wrap.setObjectName("header")
        kw = QVBoxLayout(self.kitt_wrap)
        kw.setContentsMargins(0, 2, 0, 2)
        self.kitt_scanner = KittScanner(self.colors)
        kw.addWidget(self.kitt_scanner)
        self.main_layout.addWidget(self.kitt_wrap)

    # ---------------- Body ----------------
    def setup_body(self):
        body = QWidget()
        bl = QHBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)

        # left (wide) column
        self.left_scroll = QScrollArea()
        self.left_scroll.setWidgetResizable(True)
        self.left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.left_scroll.setFrameShape(QFrame.Shape.NoFrame)
        left = QWidget()
        self.left_col = QVBoxLayout(left)
        self.left_col.setContentsMargins(16, 12, 16, 16)
        self.left_col.setSpacing(12)
        self.left_scroll.setWidget(left)
        bl.addWidget(self.left_scroll, stretch=1)

        # right (narrow) column
        self.right_scroll = QScrollArea()
        self.right_scroll.setWidgetResizable(True)
        self.right_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.right_scroll.setFrameShape(QFrame.Shape.NoFrame)
        right = QWidget()
        right.setFixedWidth(310)
        self.right_col = QVBoxLayout(right)
        self.right_col.setContentsMargins(8, 12, 16, 16)
        self.right_col.setSpacing(12)
        self.right_scroll.setWidget(right)
        bl.addWidget(self.right_scroll, stretch=0)

        self.main_layout.addWidget(body, stretch=1)

        # panels, in the order of the original launcher
        self.home_panel = HomePanel(colors=self.colors, standalone=False)
        self.servers_panel = ServersPanel()
        self.voice_panel = VoicePanel()
        self.settings_panel = SettingsPanel()
        self.cache_panel = CachePanel()
        self.log_panel = LogPanel()
        self.install_panel = InstallPanel()
        self.about_panel = AboutPanel()

        self.left_sections = [
            (self.home_panel, "section_start", "START"),
            (self.servers_panel, "server_selection", "Server Auswahl"),
            (self.voice_panel, "section_voice", "TEAMSPEAK / VOICE"),
            (self.settings_panel, "options", "Optionen"),
            (self.cache_panel, "cache_status", "Cache"),
            (self.log_panel, "log", "Log"),
        ]
        self.right_sections = [
            (self.install_panel, "installation", "Installation"),
        ]

        self.left_widgets = []
        self.right_widgets = []

        for panel, key, fallback in self.left_sections:
            card = self._add_section(self.left_col, panel, key, fallback)
            self.left_widgets.append((card, panel))
        self.left_col.addStretch()

        for panel, key, fallback in self.right_sections:
            card = self._add_section(self.right_col, panel, key, fallback)
            self.right_widgets.append((card, panel))
        self.right_col.addStretch()

        # status bar
        self.status_bar = self.statusBar()
        self.status_bar.setObjectName("statusBar")
        self.status_label = QLabel("Bereit")
        self.status_bar.addPermanentWidget(self.status_label)
        spacer = QLabel()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.status_bar.addWidget(spacer)
        self.status_version = QLabel(APP_VERSION_TEXT)
        self.status_version.setObjectName("subtitleLabel")
        self.status_bar.addPermanentWidget(self.status_version)

    def _add_section(self, column, panel, key, fallback):
        """Wrap a panel in a titled, collapsible card."""
        card = QFrame()
        card.setObjectName("sectionCard")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)

        head = QFrame()
        head.setObjectName("sectionHeader")
        head.setCursor(Qt.CursorShape.PointingHandCursor)
        head.mousePressEvent = (lambda ev, c=card, h=head: self._header_clicked(ev, c, h))
        hh = QHBoxLayout(head)
        hh.setContentsMargins(12, 8, 12, 8)
        title = QLabel(fallback)
        title.setObjectName("sectionTitle")
        title._lang_key = key
        title._lang_fallback = fallback
        hh.addWidget(title)
        hh.addStretch()

        # NOTE: the plain v/> glyphs are easy to miss on a dark surface, so the
        # header itself is clickable too and the caret is drawn large.
        toggle_btn = QPushButton(chr(0x25BC))   # black down-pointing triangle
        toggle_btn.setObjectName("sectionToggle")
        toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle_btn.setFixedSize(30, 30)
        toggle_btn.clicked.connect(lambda checked=False, c=card: self.toggle_section(c))
        ToolTip(toggle_btn, "toggle_options")
        hh.addWidget(toggle_btn)

        cv.addWidget(head)

        body = QFrame()
        body.setObjectName("sectionBody")
        bv = QVBoxLayout(body)
        bv.setContentsMargins(10, 10, 10, 10)
        bv.addWidget(panel)
        cv.addWidget(body)

        card._panel = panel
        card._body = body
        card._toggle_btn = toggle_btn
        card._section_title = title
        card._collapsed = False

        column.addWidget(card)
        return card

    def setup_connections(self):
        self.home_panel.launch_requested.connect(self.launch_game)
        self.home_panel.mode_changed.connect(self.set_game_mode)
        self._mapping_status_sig.connect(self.update_status_direct)
        self.servers_panel.server_selected.connect(self.connect_to_server)
        self.settings_panel.colors_changed.connect(self.apply_colors)
        self.settings_panel.language_changed.connect(self.apply_language)

    # ---------------- Section collapse ----------------
    def toggle_section(self, card):
        """Collapse/expand one section.

        Uses an explicit flag rather than isVisible(): when the window itself
        is hidden Qt reports isVisible()==False for every child, which made the
        toggle useless right after "verschleiern".
        """
        card._collapsed = not getattr(card, "_collapsed", False)
        self._apply_section_state(card)
        self.adjust_window_height()

    def _header_clicked(self, event, card, head):
        """Clicking anywhere on a section header toggles it."""
        # ignore clicks that land on the caret button itself, it has its own handler
        child = head.childAt(event.position().toPoint())
        if child is card._toggle_btn or card._toggle_btn.isAncestorOf(child):
            return
        self.toggle_section(card)

    def _apply_section_state(self, card):
        if getattr(card, "_collapsed", False):
            card._body.hide()
            card._toggle_btn.setText(chr(0x25B6))   # right-pointing triangle
        else:
            card._body.show()
            card._toggle_btn.setText(chr(0x25BC))   # down-pointing triangle

    def _set_all_sections(self, collapsed):
        for card, _panel in self.left_widgets + self.right_widgets:
            card._collapsed = collapsed
            self._apply_section_state(card)

    # ---------------- Conceal ----------------
    def toggle_conceal(self):
        from launcher_core import t
        self.concealed = not self.concealed
        if self.concealed:
            self.conceal_btn.setText(chr(0x2727) + " " + t("launcher_unconceal", "Launcher entschleiern!"))
            self.conceal_btn.setStyleSheet(
                "background-color: #2e7d32; color: #FFFFFF; border: none; "
                "border-radius: 6px; padding: 8px 16px; font-weight: bold;")
            self._set_all_sections(True)
            self.kitt_wrap.setVisible(False)
            self.brand_wrap.setVisible(False)
            self.adjust_window_height()
            self.update_status(t("conceal", "Launcher verschleiert"), 2000)
        else:
            self.conceal_btn.setText(chr(0x2756) + " " + t("launcher_conceal", "Launcher verschleiern!"))
            self.conceal_btn.setStyleSheet(
                "background-color: #8b0000; color: #FFFFFF; border: none; "
                "border-radius: 6px; padding: 8px 16px; font-weight: bold;")
            self._set_all_sections(False)
            self.kitt_wrap.setVisible(True)
            self.brand_wrap.setVisible(True)
            self._restore_window_height()
            self.update_status(t("conceal", "Launcher entschleiert"), 2000)

    # ---------------- Window height ----------------
    def adjust_window_height(self):
        """Shrink the window to whatever is actually visible (snap to content)."""
        try:
            if not self.concealed:
                h = self.height()
                if h and h >= 200:
                    self._expanded_height = h
                return

            self.central_widget.layout().activate()

            def column_height(widgets):
                total = 12
                for card, _panel in widgets:
                    if not card.isVisible():
                        continue
                    total += card._section_title.sizeHint().height() + 18
                    if not getattr(card, "_collapsed", False):
                        total += card._body.sizeHint().height() + 20
                return total

            content = max(
                column_height(self.left_widgets),
                column_height(self.right_widgets),
            )
            chrome = (60 if self.kitt_wrap.isVisible() else 0) + 46
            target = max(220, min(content + chrome, 950))
            self.setMinimumHeight(200)
            self.resize(self.width(), target)
        except Exception:
            pass

    def _restore_window_height(self):
        try:
            h = getattr(self, "_expanded_height", None) or 860
            self.setMinimumHeight(200)
            self.resize(self.width(), h)
        except Exception:
            pass

    def _ensure_shortcut(self):
        """Create the desktop shortcut once, using the active app icon."""
        try:
            from .shortcuts import ensure_shortcut
            user_icon = self.config.get("icon_path")
            ensure_shortcut(icon=user_icon if (user_icon and Path(user_icon).exists()) else None)
        except Exception:
            pass

    # ---------------- System tray ----------------
    def setup_tray(self):
        """Tray icon: open, conceal, quit - so the launcher can stay in the
        background while the game runs."""
        try:
            from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
        except ImportError:
            self.tray = None
            return
        try:
            self.tray = QSystemTrayIcon(self)
            menu = QMenu()
            act_open = menu.addAction("Oeffnen")
            act_open.triggered.connect(self.show_normal)
            act_conceal = menu.addAction("Verschleiern")
            act_conceal.triggered.connect(self.toggle_conceal)
            menu.addSeparator()
            act_quit = menu.addAction("Beenden")
            act_quit.triggered.connect(self.really_quit)
            self.tray.setContextMenu(menu)
            self.tray.setToolTip("ZauberPoets Launcher")
            self.tray.activated.connect(self._tray_clicked)
            self.tray.show()
        except Exception:
            self.tray = None

    def _tray_clicked(self, reason):
        try:
            from PyQt6.QtWidgets import QSystemTrayIcon
            if reason == QSystemTrayIcon.ActivationReason.Trigger:
                self.show_normal()
        except Exception:
            pass

    def show_normal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def really_quit(self):
        self._quitting = True
        if self.tray is not None:
            try:
                self.tray.hide()
            except Exception:
                pass
        self.close()

    # ---------------- Icons ----------------
    def _icon_candidates(self):
        roots = []
        frozen_root = getattr(sys, "_MEIPASS", None)
        if frozen_root:
            roots.append(Path(frozen_root) / "assets")
        roots.append(BASE_DIR / "assets")
        roots.append(BASE_DIR.parent / "assets")
        roots.append(Path(sys.executable).parent / "assets")
        return [r / "dundee_icon.ico" for r in roots]

    def load_icon(self):
        try:
            from PyQt6.QtGui import QIcon
            user = self.config.get("icon_path")
            if user and Path(user).exists():
                ic = QIcon(str(user))
                if not ic.isNull():
                    return ic
            for cand in self._icon_candidates():
                try:
                    if cand.exists():
                        ic = QIcon(str(cand))
                        if not ic.isNull():
                            return ic
                except Exception:
                    continue
            return QIcon()
        except Exception:
            from PyQt6.QtGui import QIcon
            return QIcon()

    def apply_icon(self, icon=None):
        if icon is not None:
            self._icon = icon
        else:
            self._icon = self.load_icon()
        try:
            self.setWindowIcon(self._icon)
            if self.tray is not None:
                self.tray.setIcon(self._icon)
        except Exception:
            pass

    def choose_icon(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Symbol waehlen", "",
            "Icons (*.ico *.png *.jpg *.jpeg *.bmp);;Alle Dateien (*)")
        if not path:
            return None
        self.config["icon_path"] = str(path)
        try:
            save_config(self.config)
        except Exception:
            pass
        self.apply_icon()
        return path

    def reset_icon(self):
        self.config.pop("icon_path", None)
        try:
            save_config(self.config)
        except Exception:
            pass
        self.apply_icon()

    # ---------------- Branding ----------------
    def apply_branding(self, title=None, logo_path=None, show_logo=None):
        """Set the centred title above the K.I.T.T. light and the logo below it."""
        from launcher_core import save_config as _save
        if title is not None:
            self.brand_title.setText(title)
            self.app_title.setText("")
            self.config['branding_title'] = title
        if show_logo is not None:
            self.config['branding_show_logo'] = bool(show_logo)
        if logo_path is not None:
            self.config['branding_logo'] = str(logo_path) if logo_path else ""

        self._load_branding_logo()

        try:
            _save(self.config)
        except Exception:
            pass

    def choose_logo(self):
        """Let the user pick an image file for the logo under the title."""
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Logo waehlen", "",
            "Bilder (*.png *.jpg *.jpeg *.bmp *.gif *.ico);;Alle Dateien (*)")
        if not path:
            return None
        self.apply_branding(logo_path=path)
        return path

    def _seed_default_logo(self):
        """Ship the Dundee logo as the default image so the slot is filled.

        A user override always wins, and the file is looked up next to the app
        as well as in the PyInstaller bundle.
        """
        if self.config.get('branding_logo'):
            return
        candidates = [
            BASE_DIR / "assets" / "dundee_logo.png",
            BASE_DIR.parent / "assets" / "dundee_logo.png",
            Path(sys.executable).parent / "assets" / "dundee_logo.png",
        ]
        frozen_root = getattr(sys, "_MEIPASS", None)
        if frozen_root:
            candidates.insert(0, Path(frozen_root) / "assets" / "dundee_logo.png")
        for c in candidates:
            try:
                if c.exists():
                    self.config['branding_logo'] = str(c)
                    self.config['branding_show_logo'] = True
                    return
            except Exception:
                continue

    def _load_branding_logo(self):
        path = self.config.get('branding_logo') or ""
        show = self.config.get('branding_show_logo', True)
        if not path or not show or not Path(path).exists():
            self.brand_logo.clear()
            self.brand_logo.setVisible(False)
            return
        try:
            from PyQt6.QtGui import QPixmap
            pm = QPixmap(path)
            if pm.isNull():
                self.brand_logo.clear()
                self.brand_logo.setVisible(False)
                return
            max_h = 92
            if pm.height() > max_h:
                pm = pm.scaledToHeight(max_h, Qt.TransformationMode.SmoothTransformation)
            self.brand_logo.setPixmap(pm)
            self.brand_logo.setVisible(True)
        except Exception:
            self.brand_logo.clear()
            self.brand_logo.setVisible(False)

    # ---------------- Colours ----------------
    def apply_colors(self, colors):
        self.colors = style.merge_colors(colors)
        self._restyle()
        self.kitt_scanner.set_colors(self.colors)
        self.home_panel.apply_colors(self.colors)
        self.colors_changed.emit(self.colors)

    def apply_fonts(self, font_dict=None):
        if font_dict:
            self.fonts = font_mod.merge_fonts(font_dict)
        self._restyle()

    def set_game_mode(self, mode):
        """Swap the typography when the game mode changes (RedM vs FiveM).
        Also sync the ServersPanel game filter to match the selected mode."""
        self._game_mode = mode
        self._restyle()
        
        # Sync ServersPanel game filter to follow the HomePanel mode
        if hasattr(self, 'servers_panel') and self.servers_panel:
            filter_text = 'RedM' if mode in ('redm', GAME_MODE_REDM, 0) else 'FiveM'
            idx = self.servers_panel.game_filter.findText(filter_text)
            if idx >= 0:
                self.servers_panel.game_filter.setCurrentIndex(idx)
                # Trigger filter to refresh the server list
                self.servers_panel.filter_servers()

    def _restyle(self):
        base = self.fonts
        # per-mode typography takes over when enabled
        merged = font_mod.merge_fonts(base)
        if merged.get('per_mode') and isinstance(merged.get(self._game_mode), dict):
            active = dict(merged[self._game_mode])
        else:
            active = dict(merged)
        self._active_font = active

        self.setStyleSheet(style.generate_style(self.colors, active))
        self._apply_brand_font(active)

        # typography also reaches the K.I.T.T. quote and the log body
        try:
            self.kitt_scanner.set_font(active)
        except Exception:
            pass
        try:
            self.log_panel.apply_font(active)
        except Exception:
            pass

    def _apply_brand_font(self, active):
        """Apply family/size to the brand title and add a glow if requested."""
        try:
            from PyQt6.QtGui import QFont, QFontMetrics
            fam = font_mod.resolve_family(active.get('family'))
            size = int(24 * float(active.get('scale', 1.0)))
            qf = QFont(fam)
            qf.setPointSize(max(10, size))
            qf.setBold(bool(active.get('bold_title', True)))
            self.brand_title.setFont(qf)
            self._apply_glow(self.brand_title, bool(active.get('glow')))
        except Exception:
            pass

    def _apply_glow(self, widget, on):
        try:
            from PyQt6.QtWidgets import QGraphicsDropShadowEffect
            from PyQt6.QtGui import QColor
            if on:
                eff = QGraphicsDropShadowEffect(widget)
                eff.setBlurRadius(18)
                eff.setColor(QColor(self.colors.get('accent', '#FF4F00')))
                eff.setOffset(0, 0)
                widget.setGraphicsEffect(eff)
            else:
                widget.setGraphicsEffect(None)
        except Exception:
            pass

    # ---------------- Language ----------------
    def apply_language(self, lang):
        import launcher_core
        try:
            launcher_core.set_language(lang)
        except Exception:
            pass
        self.config['language'] = lang
        try:
            save_config(self.config)
        except Exception:
            pass
        self.retranslate()

    def retranslate(self):
        from launcher_core import t

        concealed = self.concealed
        if concealed:
            self.conceal_btn.setText(chr(0x2727) + " " + t("launcher_unconceal", "Launcher entschleiern!"))
        else:
            self.conceal_btn.setText(chr(0x2756) + " " + t("launcher_conceal", "Launcher verschleiern!"))

        for card, _panel in self.left_widgets + self.right_widgets:
            label = card._section_title
            label.setText(t(getattr(label, "_lang_key", ""),
                            getattr(label, "_lang_fallback", "")))

        for _card, panel in self.left_widgets + self.right_widgets:
            if hasattr(panel, "retranslate"):
                try:
                    panel.retranslate()
                except Exception:
                    pass

    # ---------------- Launch / connect ----------------
    def launch_game(self, game_mode, clear_cache):
        self.status_label.setText("Starte...")
        self.home_panel.start_btn.setEnabled(False)

        def do_launch():
            messages = []
            try:
                if clear_cache:
                    self.status_label.setText("Lösche Cache...")
                    from launcher_core import CACHE_PATH, CACHE_FOLDERS
                    clear_cache(CACHE_PATH, CACHE_FOLDERS, log_callback=messages.append)

                if game_mode == GAME_MODE_REDM:
                    ok = start_redm(find_redm(), log_callback=messages.append)
                else:
                    ok = start_fivem(find_fivem(), log_callback=messages.append)

                last = messages[-1] if messages else "Fertig"
                self.update_status(last, 5000)
                if ok:
                    QMessageBox.information(self, "Start", "Spiel gestartet!")
                else:
                    QMessageBox.warning(self, "Start", "Start fehlgeschlagen: " + last)
            except Exception as e:
                QMessageBox.critical(self, "Fehler", str(e))
            finally:
                self.home_panel.start_btn.setEnabled(True)

        threading.Thread(target=do_launch, daemon=True).start()

    def connect_to_server(self, server):
        target = "%s:%s" % (server.get('host', ''), server.get('port', 30120))
        game_mode = server.get('game_mode', GAME_MODE_REDM)
        redm_path = find_redm() if game_mode == GAME_MODE_REDM else None
        fivem_path = find_fivem() if game_mode == GAME_MODE_FIVEM else None
        self.status_label.setText("Verbinde mit " + target + " ...")

        # applied after the connect attempt so the game start is never blocked
        mapping = self.mapping_for_server(server)

        global_cfg = load_config()
        if mapping:
            sync_enabled, update_channel = resolve_sync_for_server(mapping, global_cfg)
        else:
            sync_enabled = global_cfg.get('sync_enabled', True)
            update_channel = global_cfg.get(
                'update_channel', DEFAULT_SYNC_CONFIG['update_channel'])

        def do_connect():
            messages = []
            try:
                set_last_server(
                    game_mode, server,
                    log_callback=messages.append,
                    sync_enabled=sync_enabled,
                    update_channel=update_channel,
                )
                ok = direct_connect_to_server(
                    game_mode, target,
                    redm_path=redm_path, fivem_path=fivem_path,
                    log_callback=messages.append,
                )
                last = messages[-1] if messages else "Fertig"

                if ok and mapping:
                    self.apply_mapping(mapping, messages.append)

                self.update_status("Verbunden" if ok else last, 5000)
                if not ok:
                    QMessageBox.warning(self, "Verbindung", last)
            except Exception as e:
                QMessageBox.critical(self, "Fehler", str(e))

        threading.Thread(target=do_connect, daemon=True).start()

    # ---------- server -> ts -> nickname -> plugin mapping ----------
    def mapping_for_server(self, server):
        """Look up the full mapping for a server (may be empty)."""
        try:
            from launcher_core import get_mapping_for_server, load_config
            # read it fresh: the panel writes into its own copy of the config
            raw = (load_config() or {}).get('voice_plugin_map') or {}
            if not isinstance(raw, dict):
                return None
            entry = get_mapping_for_server(server, raw)
            if entry.get('plugin') in (None, '', 'none') and not entry.get('ts'):
                return None
            return entry
        except Exception:
            return None

    def apply_mapping(self, entry, log=None):
        """Apply a mapping: set the voice plugin, then join the TS server.

        Runs on a background thread; every Qt-affecting step is handed back to
        the GUI thread through a signal.
        """
        plugin = entry.get('plugin')
        game_mode = self._game_mode
        ts = entry.get('ts')
        nickname = entry.get('nickname') or ''
        if not nickname:
            nickname = (self.voice_panel.ts_username.text().strip()
                        if hasattr(self, 'voice_panel') else '')

        if plugin and plugin != 'none':
            try:
                from launcher_core import apply_voice_plugin_choice
                ts_path = find_teamspeak()
                apply_voice_plugin_choice(plugin, game_mode,
                                          ts_path=ts_path, log_callback=log)
            except Exception as e:
                self._mapping_status_sig.emit("Plugin fehlgeschlagen: %s" % e)
                return

        if not ts:
            return
        try:
            from launcher_core import connect_teamspeak_to_server, _split_ts_address
            host, port = _split_ts_address(
                ts.get('host') if isinstance(ts, dict) else ts)
            if isinstance(ts, dict):
                port = ts.get('port', port)
            ts_path = find_teamspeak()
            self._mapping_status_sig.emit(
                "Verbinde TeamSpeak mit %s ..." % (ts.get('name', host) if isinstance(ts, dict) else host))
            result = connect_teamspeak_to_server(host, port, nickname, ts_path)
            ok, msg = result if isinstance(result, tuple) else (bool(result), "")
            self._mapping_status_sig.emit(msg if msg else
                                          ("TeamSpeak verbunden" if ok else "TeamSpeak nicht verbunden"))
        except Exception as e:
            self._mapping_status_sig.emit("TeamSpeak Fehler: %s" % e)

    # ---------------- Windows 11 ----------------
    def apply_windows_enhancements(self):
        if os.name != "nt":
            return
        try:
            import ctypes
            from ctypes import wintypes
            DwmSetWindowAttribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
            if DwmSetWindowAttribute:
                hwnd = int(self.winId())
                value = wintypes.BOOL(1)
                DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
                try:
                    DwmSetWindowAttribute(hwnd, 1029, ctypes.byref(value), ctypes.sizeof(value))
                except Exception:
                    pass
        except Exception:
            pass

    def update_status_direct(self, message):
        self.status_label.setText(message)

    def update_status(self, message, timeout=3000):
        self.status_label.setText(message)
        if timeout > 0:
            QTimer.singleShot(timeout, lambda: self.status_label.setText("Bereit"))

    def closeEvent(self, event):
        """Closing the window hides it into the tray; the tray menu quits."""
        if getattr(self, "_quitting", False) or getattr(self, "tray", None) is None:
            super().closeEvent(event)
            return
        # just hide to the tray - no balloon notification, nothing that could
        # flash over the game
        event.ignore()
        self.hide()


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())