"""Start/stop switch for the Pauli & Co Federwiege."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PauliConfigEntry
from .entity import PauliEntity

SWITCH = SwitchEntityDescription(key="running", translation_key="swing")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PauliConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([PauliSwingSwitch(entry.runtime_data, SWITCH)])


class PauliSwingSwitch(PauliEntity, SwitchEntity):
    """Writes "1"/"0" to the running characteristic."""

    @property
    def is_on(self) -> bool | None:
        raw = self.raw_value
        return None if raw is None else raw not in ("0", "")

    async def async_turn_on(self, **kwargs: Any) -> None:
        # Always written, even if already on: the motor sometimes only does a
        # single bounce on the first start and needs the command again.
        await self.coordinator.async_write("running", "1")

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_write("running", "0")
