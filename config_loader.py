# config_loader.py
# Reads settings.cfg. Hand-rolled in 2013. Cleaned up 2026.

SETTINGS_FILE: str = "settings.cfg"

KNOWN_KEYS: list[str] = [
    "service_interval_km",
    "warn_at_percent",
    "report_title",
    "history_file",
    "log_file",
    "mileage_unit",
]


def load_settings(path: str | None = None) -> dict:
    """Load key/value pairs from settings.cfg (or a custom path).

    Unknown keys are silently ignored; a typo in the config file will never
    surface as an error — this is a known limitation inherited from 2013.
    All values are returned as strings; callers must cast as needed.
    """
    if path is None:
        path = SETTINGS_FILE
    settings: dict = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if key in KNOWN_KEYS:
                settings[key] = value
    return settings


def get_int(settings: dict, key: str, fallback: int) -> int:
    """Return settings[key] as int, or fallback if the key is absent or non-numeric."""
    if key in settings:
        try:
            return int(settings[key])
        except ValueError:
            return fallback
    return fallback


def get_setting(settings: dict, key: str, fallback: str = "") -> str:
    """Return settings[key] as a string, or fallback if the key is absent."""
    return settings.get(key, fallback)
