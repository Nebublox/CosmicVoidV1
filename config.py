"""
CosmicVoidV1 Configuration Proxy

Provides dynamic access to the settings stored in user/settings.json.
Attribute access on this module is forwarded to the central settings_manager.
"""

# Proxy all attribute access to settings_manager
from core.settings_manager import settings as _settings

def __getattr__(name):
    """Forward all config.NAME to settings_manager."""
    return getattr(_settings, name)

def __dir__():
    """Enable IDE autocompletion by exposing active CosmicVoidV1 settings."""
    return list(_settings._config.keys())