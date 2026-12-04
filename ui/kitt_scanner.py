#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KittScanner - inline K.I.T.T. (Knight Rider) scanner for the unified launcher.

Renders as a plain widget so it lives *inside* the launcher window (under the
header) instead of a separate floating overlay. All colors are configurable
through the launcher's color settings.

Implementation notes: the blocks are QFrames with WA_StyledBackground set,
because a plain QWidget nested inside a layout often does not paint its
stylesheet background at all.
"""

import random
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt, QTimer

DEFAULT_QUOTES = [
    "Das ist kein Messer... DAS ist ein Messer.",
    "Mick Dundee wäre stolz auf dich.",
    "Walkabout gestartet.",
    "G'day, Partner. Bereit für den Outback?",
    "Krokodil-Alarm in der Nähe!",
    "Revolver geputzt, Hut aufgesetzt.",
    "High Noon in 5... 4... 3...",
    "Der Saloon öffnet gleich.",
    "Pferd gesattelt, Steckbrief dabei.",
    "Busch-Telefon klingelt. Geh ran.",
    "Die Prärie ruft. Wer wird schon müde?",
    "Känguru-Staffel: Du bist dran.",
    "Ein Bier am Billabong kann nicht schaden.",
    "Zuckerwatte des Grauens entdeckt.",
    "Sonnengeröll? Nein, das ist dein Hut.",
    "Outback-Navi: Geradeaus bis zum Horizont.",
    "Dingo-Freundschaft angebahnt.",
    "Kein Krokodil, nur ein entspannter Alligator.",
    "Dundee-Style: Ohne Werkzeug, mit Charisma.",
    "Der Sheriff grüßt aus der Ferne.",
]

DEFAULT_COLORS = {
    "kitt_focus": "#ff0000",
    "kitt_trail2": "#8b0000",
    "kitt_trail1": "#4a0000",
    "kitt_off": "#200000",
}


class KittBlock(QFrame):
    """A single block of the scanner bar."""

    WIDTH = 44
    HEIGHT = 22

    def __init__(self, colors, parent=None):
        super().__init__(parent)
        self.colors = dict(colors)
        # Repaint the stylesheet background reliably, even when nested.
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.set_state(0)

    def set_colors(self, colors):
        self.colors = dict(colors)
        self.set_state(getattr(self, "_state", 0))

    def set_state(self, state):
        self._state = state
        palette = {
            0: self.colors.get("kitt_off", DEFAULT_COLORS["kitt_off"]),
            1: self.colors.get("kitt_trail1", DEFAULT_COLORS["kitt_trail1"]),
            2: self.colors.get("kitt_trail2", DEFAULT_COLORS["kitt_trail2"]),
            3: self.colors.get("kitt_focus", DEFAULT_COLORS["kitt_focus"]),
        }
        self.setStyleSheet(
            f"background-color: {palette[state]}; border: none; border-radius: 3px;"
        )


class KittScanner(QFrame):
    """Inline K.I.T.T. scanner bar, optionally with a rotating quote."""

    BLOCK_COUNT = 12
    STEP_MS = 80
    QUOTE_MS = 3000

    def __init__(self, colors=None, show_quote=True, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("background: transparent;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(40 if show_quote else 28)

        self.colors = dict(DEFAULT_COLORS)
        if colors:
            self.colors.update({k: v for k, v in colors.items() if k.startswith("kitt_")})
        self.show_quote = show_quote
        self.quotes = list(DEFAULT_QUOTES)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(0)

        # Scanner bar: blocks live directly in this layout, centred via stretches.
        # (Nesting them inside an extra QWidget stopped them from painting.)
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(6)
        bar.addStretch(1)

        self.blocks = []
        for _ in range(self.BLOCK_COUNT):
            block = KittBlock(self.colors)
            self.blocks.append(block)
            bar.addWidget(block)

        bar.addStretch(1)
        layout.addLayout(bar)

        # Quote label
        if self.show_quote:
            self.quote_label = QLabel(random.choice(self.quotes))
            self.quote_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.quote_label.setObjectName("kittQuote")
            layout.addWidget(self.quote_label)
        else:
            self.quote_label = None

        # Animation state
        self.active = True
        self.step = 0
        self.direction = 1

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.animate)
        self.anim_timer.start(self.STEP_MS)

        if self.quote_label is not None:
            self.quote_timer = QTimer(self)
            self.quote_timer.timeout.connect(self.rotate_quote)
            self.quote_timer.start(self.QUOTE_MS)

    # ---------- colors ----------
    def set_colors(self, colors):
        """Update scanner colors (from the user's color settings)."""
        self.colors.update({k: v for k, v in colors.items() if k.startswith("kitt_")})
        for block in self.blocks:
            block.set_colors(self.colors)

    # ---------- typography ----------
    def set_font(self, font_dict):
        """Apply the user's font to the quote line under the bar.

        Uses setFont() for family/italic/size (that works for QLabel) and keeps
        the stylesheet for colour only, so the global QWidget rule cannot win.
        """
        if self.quote_label is None:
            return
        try:
            from PyQt6.QtGui import QFont
            from ..fonts import resolve_family, scaled
            fam = resolve_family((font_dict or {}).get("family"))
            size = max(9, scaled(font_dict)(11))
            qf = QFont(fam)
            qf.setPointSize(size)
            qf.setItalic(True)
            self.quote_label.setFont(qf)
        except Exception:
            pass

    # ---------- animation ----------
    def animate(self):
        if not self.active:
            return
        for block in self.blocks:
            block.set_state(0)

        idx = self.step
        self.blocks[idx].set_state(3)

        # Tail effect
        for offset, state in ((1, 2), (2, 1)):
            j = idx - offset * self.direction
            if 0 <= j < self.BLOCK_COUNT:
                self.blocks[j].set_state(state)

        self.step += self.direction
        if self.step >= self.BLOCK_COUNT - 1 or self.step <= 0:
            self.direction *= -1

    def rotate_quote(self):
        if self.active and self.quote_label is not None:
            self.quote_label.setText(random.choice(self.quotes))

    def set_active(self, active):
        """Start/stop the animation without destroying the widget."""
        self.active = active
        if active:
            if not self.anim_timer.isActive():
                self.anim_timer.start(self.STEP_MS)
            if self.quote_label is not None and not self.quote_timer.isActive():
                self.quote_timer.start(self.QUOTE_MS)
        else:
            self.anim_timer.stop()
            if self.quote_label is not None:
                self.quote_timer.stop()
            for block in self.blocks:
                block.set_state(0)

    def is_active(self):
        return self.active