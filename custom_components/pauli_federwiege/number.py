"""Level control for the Pauli & Co Federwiege."""

from __future__ import annotations

from homeassistant.components.number import (
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PauliConfigEntry
from .const import LEVEL_MAX, LEVEL_MIN
from .entity import PauliEntity

LEVEL = NumberEntityDescription(
    key="level",
    translation_key="level_control",
    native_min_value=LEVEL_MIN,
    native_max_value=LEVEL_MAX,
    native_step=1,
    mode=NumberMode.SLIDER,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PauliConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([PauliLevelNumber(entry.runtime_data, LEVEL)])


class PauliLevelNumber(PauliEntity, NumberEntity):
    @property
    def native_value(self) -> float | None:
        try:
            return float(int(self.raw_value or ""))
        except ValueError:
            return None

    async def async_set_native_value(self, value: float) -> None:
        level = max(LEVEL_MIN, min(LEVEL_MAX, round(value)))
        await self.coordinator.async_write("level", str(level))
