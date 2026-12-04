#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Typography for the unified launcher.

Presets give the two game modes a distinct character (a western face for RedM,
something modern/flashy for FiveM) while every value stays user editable:

    ui_fonts = {
        "family":      "Rye",
        "scale":       1.0,
        "bold_title":  True,
        "glow":        True,
        "per_mode":    True,
        "redm":        {"family": "Rye", "scale": 1.0, "bold_title": True, "glow": True},
        "fivem":       {"family": "Bahnschrift", "scale": 1.0, "bold_title": True, "glow": False},
    }

Only fonts actually installed can be used, so presets fall back to a safe
default and the settings UI marks which ones are unavailable.
"""

import sys
from pathlib import Path
from PyQt6.QtGui import QFontDatabase

# Fonts we would love to ship. Anything missing on this machine falls back.
PREFERRED_FONTS = (
    "Rye", "Ewert", "Alfa Slab One", "Bevan",
    "Bahnschrift", "Segoe UI", "Arial Black", "Impact", "Georgia",
    "Trebuchet MS", "Verdana", "Tahoma", "Times New Roman", "Consolas",
    "Cambria", "Franklin Gothic Medium", "Gill Sans MT", "Lucida Console",
)

SAFE_FALLBACK = "Segoe UI"

# Western display faces we ship ourselves (SIL Open Font License) so the look
# does not depend on what the user happens to have installed.
BUNDLED_FONTS = {
    "Rye": "Rye-Regular.ttf",
    "Ewert": "Ewert-Regular.ttf",
    "Alfa Slab One": "AlfaSlabOne-Regular.ttf",
    "Bevan": "Bevan-Regular.ttf",
}

PRESETS = {
    "Western (RedM)": {
        "family": "Rye", "scale": 1.0, "bold_title": True, "glow": True,
        "_note": "Klobiger Westernton - perfekt fuer RedM",
    },
    "Wanted Poster": {
        "family": "Ewert", "scale": 1.05, "bold_title": True, "glow": True,
        "_note": "Steckbrief-Optik, dunkler Hintergrund",
    },
    "Wanted Poster (Slab)": {
        "family": "Alfa Slab One", "scale": 1.0, "bold_title": True, "glow": True,
        "_note": "Fette Schriftplaketten",
    },
    "Modern Fancy (FiveM)": {
        "family": "Bahnschrift", "scale": 1.0, "bold_title": True, "glow": False,
        "_note": "Klar und modern fuer FiveM",
    },
    "Neon Night": {
        "family": "Bahnschrift", "scale": 1.1, "bold_title": True, "glow": True,
        "_note": "Groesser mit Leuchten",
    },
    "Compact": {
        "family": "Segoe UI", "scale": 0.9, "bold_title": False, "glow": False,
        "_note": "Klein und platzsparend",
    },
    "Accessible": {
        "family": "Verdana", "scale": 1.25, "bold_title": True, "glow": False,
        "_note": "Deutlich groesser und gut lesbar",
    },
    "Classic": {
        "family": "Georgia", "scale": 1.05, "bold_title": False, "glow": False,
        "_note": "Serifen-Schrift, ruhig",
    },
}


def default_fonts():
    return {
        "family": SAFE_FALLBACK,
        "scale": 1.0,
        "bold_title": True,
        "glow": False,
        "per_mode": False,
        "redm": dict(PRESETS["Western (RedM)"]),
        "fivem": dict(PRESETS["Modern Fancy (FiveM)"]),
    }


def available_families():
    """Return the fonts that can actually be used.

    Bundled fonts are registered first so the western faces are always present,
    whether or not the user has them installed.
    """
    register_bundled_fonts()
    try:
        families = QFontDatabase.families()
    except Exception:
        return [SAFE_FALLBACK]

    out = []
    # our own faces first, in a sensible reading order
    for name in BUNDLED_FONTS.keys():
        if name in families and name not in out:
            out.append(name)
    for f in PREFERRED_FONTS:
        if f in families and f not in out:
            out.append(f)
    for f in families:
        if f not in out and not f.startswith("@"):
            out.append(f)
    return out or [SAFE_FALLBACK]


_BUNDLED_REGISTERED = False


def _font_roots():
    """Every place a bundled font file may live."""
    roots = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.append(Path(meipass) / "fonts")
        roots.append(Path(meipass) / "assets" / "fonts")
    here = Path(__file__).resolve()
    roots.append(here.parent.parent / "assets" / "fonts")
    roots.append(here.parent.parent.parent / "assets" / "fonts")
    roots.append(Path(sys.executable).parent / "fonts")
    roots.append(Path.cwd() / "assets" / "fonts")
    seen, out = set(), []
    for r in roots:
        key = str(r).lower()
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def register_bundled_fonts():
    """Load the OFL fonts we ship so they work on any machine.

    Registers every .ttf/.otf found in the asset folder instead of relying on
    our own family names, so a renamed or added font still gets picked up.
    """
    global _BUNDLED_REGISTERED
    if _BUNDLED_REGISTERED:
        return
    try:
        for root in _font_roots():
            try:
                if not root.is_dir():
                    continue
            except Exception:
                continue
            for path in sorted(root.glob("*.ttf")) + sorted(root.glob("*.otf")):
                try:
                    QFontDatabase.addApplicationFont(str(path))
                except Exception:
                    pass
    except Exception:
        pass
    _BUNDLED_REGISTERED = True
    try:
        # only the families that actually loaded are worth offering
        global BUNDLED_FONTS_AVAILABLE
        fams = QFontDatabase.families()
        BUNDLED_FONTS_AVAILABLE = [n for n in BUNDLED_FONTS if n in fams]
    except Exception:
        BUNDLED_FONTS_AVAILABLE = []


BUNDLED_FONTS_AVAILABLE = []


def merge_fonts(values=None):
    merged = default_fonts()
    if isinstance(values, dict):
        merged.update({k: v for k, v in values.items() if k in merged})
        # nested mode dicts
        for mode in ("redm", "fivem"):
            src = values.get(mode)
            if isinstance(src, dict):
                base = dict(merged[mode])
                base.update({k: v for k, v in src.items()
                             if k in ("family", "scale", "bold_title", "glow")})
                merged[mode] = base
    return merged


def resolve_family(family):
    """Return the requested family if installed, else a safe fallback."""
    try:
        families = QFontDatabase.families()
    except Exception:
        return SAFE_FALLBACK
    if family and family in families:
        return family
    return SAFE_FALLBACK


def fonts_for_mode(fonts, game_mode):
    """Pick the active font settings, honouring the per-mode switch."""
    merged = merge_fonts(fonts)
    if merged.get("per_mode") and isinstance(merged.get(game_mode), dict):
        mode = dict(merged[game_mode])
        mode["per_mode"] = True
        return mode
    return merged


def scaled(fonts):
    """Return a callable that turns a base pixel size into the scaled one."""
    try:
        factor = float(merge_fonts(fonts).get("scale", 1.0))
    except Exception:
        factor = 1.0
    factor = max(0.7, min(factor, 2.0))

    def f(px):
        return int(round(px * factor))

    return f
