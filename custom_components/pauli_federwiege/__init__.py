"""The Pauli & Co Federwiege integration (beta, read-only)."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant

from .const import (
    CONF_KEEP_CONNECTED,
    CONF_SCAN_INTERVAL,
    DEFAULT_KEEP_CONNECTED,
    DEFAULT_SCAN_INTERVAL,
)
from .coordinator import PauliCoordinator

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
]

PauliConfigEntry = ConfigEntry[PauliCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: PauliConfigEntry) -> bool:
    """Set up a Pauli & Co motor from a config entry."""
    coordinator = PauliCoordinator(
        hass,
        entry,
        address=entry.data[CONF_ADDRESS],
        keep_connected=entry.options.get(CONF_KEEP_CONNECTED, DEFAULT_KEEP_CONNECTED),
        scan_interval=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
    )
    # Raises ConfigEntryNotReady if the motor is off / out of range; HA retries.
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_reload_on_options))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PauliConfigEntry) -> bool:
    """Unload a config entry and drop the Bluetooth connection."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_disconnect()
    return unloaded


async def _async_reload_on_options(hass: HomeAssistant, entry: PauliConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
