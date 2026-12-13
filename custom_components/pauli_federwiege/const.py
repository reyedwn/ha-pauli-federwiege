"""Constants for the Pauli & Co Federwiege integration.

All values the motor exposes are ASCII strings (e.g. b"100").
Battery, level, timer and running are confirmed on firmware 2.5 / hardware
1.7; the rest is still a guess. Writes go only to 'running' ("1"/"0") and
'level' (within LEVEL_MIN..LEVEL_MAX).
"""

from __future__ import annotations

DOMAIN = "pauli_federwiege"
LOCAL_NAME_PREFIX = "Pauli & CO"

CONF_KEEP_CONNECTED = "keep_connected"
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_KEEP_CONNECTED = True
DEFAULT_SCAN_INTERVAL = 60  # seconds
MIN_SCAN_INTERVAL = 10
MAX_SCAN_INTERVAL = 3600

# Allowed range for writing the level. 12 is the highest value seen so far;
# raise LEVEL_MAX only once the app's real maximum is known.
LEVEL_MIN = 1
LEVEL_MAX = 12
# After a write, read everything back this many seconds later.
REFRESH_AFTER_WRITE = 3

# key -> characteristic UUID (values read on every update)
CHARACTERISTICS: dict[str, str] = {
    "battery": "b2ecc691-88af-46c5-8979-c3883fc2283e",  # "100" – Akku % (bestätigt, notify)
    "status": "c804b020-9d55-44c7-b1ef-469bbd0042ec",  # "1" – Laden/Status? (notify)
    "running": "b206b37f-e7ab-4e5b-abd3-ad608f84b7f6",  # "1" – Motor läuft (bestätigt, notify, rw)
    "alert": "dd4254fd-cd9d-4a82-b16d-93934f35a6e3",  # "0" – Sicherheitsstopp? (notify, rw)
    "timer_remaining": "04eb84ff-a86d-4695-92e5-588701d83ed5",  # Timer-Restzeit in Sekunden (bestätigt)
    "timer_total": "ca1b497a-fa83-4810-be34-d217001e307f",  # Timer-Dauer in Sekunden (bestätigt)
    "level": "600441c1-fd6a-40a8-ba02-8acd479d0fc1",  # Stufe (bestätigt, notify, rw)
    "setting_24f7": "24f76ad3-2ad6-4d70-bb93-9d7fd5f691c9",  # "1,5,11"
    "value_5244": "5244aab8-b4a5-48c6-838d-fd447247e3b8",  # "100"
    "value_a4fe": "a4feaf2d-f0ae-4598-aa82-3f7c860e38a9",  # "75"
}

# Characteristics we try to subscribe to (errors are ignored).
NOTIFY_KEYS: tuple[str, ...] = ("battery", "status", "running", "alert", "level")

# Standard Device Information Service, read once per connection.
DEVICE_INFO_CHARACTERISTICS: dict[str, str] = {
    "manufacturer": "00002a29-0000-1000-8000-00805f9b34fb",
    "model": "00002a24-0000-1000-8000-00805f9b34fb",
    "hw_version": "00002a27-0000-1000-8000-00805f9b34fb",
    "sw_version": "00002a26-0000-1000-8000-00805f9b34fb",
}
