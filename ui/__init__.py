# Panels init
from .panels.home_panel import HomePanel
from .panels.servers_panel import ServersPanel
from .panels.voice_panel import VoicePanel
from .panels.cache_panel import CachePanel
from .panels.settings_panel import SettingsPanel
from .panels.about_panel import AboutPanel

__all__ = ["HomePanel", "ServersPanel", "VoicePanel", "CachePanel", "SettingsPanel", "AboutPanel"]