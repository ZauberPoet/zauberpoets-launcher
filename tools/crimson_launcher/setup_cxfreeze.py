from cx_Freeze import setup, Executable
import sys

# Dependencies
build_exe_options = {
    "packages": ["tkinter", "PIL", "threading", "urllib", "json", "pathlib"],
    "excludes": [],
    "include_files": []
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="CrimsonVeilLauncher",
    version="2.0",
    description="CrimsonVeil Launcher",
    options={"build_exe": build_exe_options},
    executables=[Executable("crimson_launcher_v3.py", base=base, target_name="CrimsonVeilLauncher.exe")]
)
