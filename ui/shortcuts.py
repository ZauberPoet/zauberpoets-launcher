#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Desktop shortcut + taskbar icon support.

Writes a normal Windows .lnk through WScript.Shell, so the launcher can offer a
desktop shortcut carrying the app icon without shipping an extra dependency.
"""
from pathlib import Path
import os
import subprocess

LINK_NAME = "ZauberPoets Launcher.lnk"
DEFAULT_ICON_NAME = "dundee_icon.ico"


def _quote(value):
    return str(value).replace("'", "''")


def _run_hidden_ps(script):
    """Run a PowerShell snippet with no console window of its own."""
    import subprocess
    kwargs = {
        "capture_output": True,
        "text": True,
        "timeout": 30,
    }
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0
            kwargs["startupinfo"] = si
        except Exception:
            pass
    subprocess.run(["powershell", "-NoProfile", "-Command", script], **kwargs)


def asset_icon():
    """Locate the bundled app icon (works from source and frozen)."""
    import sys
    here = Path(__file__).resolve()
    roots = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.append(Path(meipass) / "assets")
    roots.append(here.parent.parent / "assets")
    roots.append(Path(sys.executable).parent / "assets")
    for r in roots:
        cand = r / DEFAULT_ICON_NAME
        try:
            if cand.exists():
                return cand
        except Exception:
            continue
    return None


def shortcut_dirs(exe: Path):
    home = Path.home()
    dirs = [exe.parent]
    for d in (home / "Desktop", home / "OneDrive" / "Desktop"):
        if d.exists():
            dirs.append(d)
    seen, out = set(), []
    for d in dirs:
        if str(d) not in seen:
            seen.add(str(d))
            out.append(d)
    return out


def create_shortcut(exe=None, icon=None):
    """Create the shortcut next to the exe and on the desktop.

    Returns the list of paths written ([] when nothing could be written).
    """
    import sys
    exe = Path(exe) if exe else Path(sys.executable)
    if not icon:
        found = asset_icon()
        icon = str(found) if found else str(exe)

    made = []
    for folder in shortcut_dirs(exe):
        lnk = folder / LINK_NAME
        ps = (
            "$s = (New-Object -COM WScript.Shell).CreateShortcut('{lnk}'); "
            "$s.TargetPath = '{exe}'; "
            "$s.WorkingDirectory = '{wd}'; "
            "$s.IconLocation = '{icon}'; "
            "$s.Description = 'ZauberPoets Launcher'; "
            "$s.Save()"
        ).format(lnk=_quote(lnk), exe=_quote(exe),
                 wd=_quote(exe.parent), icon=_quote(icon))
        try:
            _run_hidden_ps(ps)
            if lnk.exists():
                made.append(str(lnk))
        except Exception:
            pass
    return made


def ensure_shortcut(exe=None, icon=None, force=False):
    """Create the desktop shortcut once, on first run."""
    import json
    import sys
    exe = Path(exe) if exe else Path(sys.executable)
    desktop = None
    home = Path.home()
    for d in (home / "Desktop", home / "OneDrive" / "Desktop"):
        if d.exists():
            desktop = d
            break
    if desktop is None:
        return []
    lnk = desktop / LINK_NAME
    if lnk.exists() and not force:
        return [str(lnk)]

    # only for the frozen app - never for a source run
    if not getattr(sys, "frozen", False):
        return []

    made = create_shortcut(exe, icon)
    if made:
        try:
            cfg_dir = Path.home() / ".zauberpoets"
            cfg_dir.mkdir(parents=True, exist_ok=True)
            marker = cfg_dir / "shortcut_created.txt"
            marker.write_text("\n".join(made) + "\n", encoding="utf-8")
        except Exception:
            pass
    return made