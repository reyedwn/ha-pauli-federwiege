"""'Start again' button for the Pauli & Co Federwiege."""

from __future__ import annotations

from typing import Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PauliConfigEntry
from .entity import PauliEntity

RESTART = ButtonEntityDescription(key="restart", translation_key="restart")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PauliConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([PauliRestartButton(entry.runtime_data, RESTART)])


class PauliRestartButton(PauliEntity, ButtonEntity):
    """Sends the start command again – like pressing start a second time in
    the app when the cradle only bounced once."""

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        return None

    async def async_press(self) -> None:
        await self.coordinator.async_write("running", "1")
