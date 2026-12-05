"""Inu uses its own limited connection, never a Home Assistant or model API key."""
DOMAIN = "inu"
BASE_URL = "https://inuwithyou.com/api/home-assistant"
KEY = "connection_key"
PLATFORMS = ["text", "sensor"]
WAKE_MAC = "wake_mac"
WAKE_BROADCAST = "wake_broadcast"
DEFAULT_WAKE_BROADCAST = "255.255.255.255"
WAKE_PLATFORMS = ["button"]
FINAL_OUTCOMES = frozenset({"queued", "completed", "already_completed", "not_found", "ambiguous", "blocked", "unsupported", "unavailable"})
