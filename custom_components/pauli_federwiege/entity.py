"""Base entity for the Pauli & Co Federwiege integration."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CHARACTERISTICS, DOMAIN
from .coordinator import PauliCoordinator


class PauliEntity(CoordinatorEntity[PauliCoordinator]):
    """Common device info, unique id and debug attributes."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PauliCoordinator, description: EntityDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.address}_{description.key}"
        meta = coordinator.device_meta
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.address)},
            connections={(CONNECTION_BLUETOOTH, coordinator.address)},
            name="Federwiege",
            manufacturer=meta.get("manufacturer", "Pauli & Co"),
            model=meta.get("model", "pure"),
            hw_version=meta.get("hw_version"),
            sw_version=meta.get("sw_version"),
        )

    @property
    def raw_value(self) -> str | None:
        return (self.coordinator.data or {}).get(self.entity_description.key)

    @property
    def available(self) -> bool:
        return super().available and self.raw_value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # Raw value + UUID help to confirm what each characteristic means.
        return {
            "raw": self.raw_value,
            "uuid": CHARACTERISTICS[self.entity_description.key],
        }
