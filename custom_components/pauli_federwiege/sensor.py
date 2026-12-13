"""Sensors for the Pauli & Co Federwiege integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PauliConfigEntry
from .entity import PauliEntity


def _to_int(raw: str) -> int | None:
    try:
        return int(raw)
    except ValueError:
        return None


@dataclass(frozen=True, kw_only=True)
class PauliSensorDescription(SensorEntityDescription):
    value_fn: Callable[[str], int | str | None] = _to_int


SENSORS: tuple[PauliSensorDescription, ...] = (
    PauliSensorDescription(
        key="battery",
        translation_key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    PauliSensorDescription(
        key="level",
        translation_key="level",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    PauliSensorDescription(
        key="timer_remaining",
        translation_key="timer_remaining",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES,
    ),
    PauliSensorDescription(
        key="timer_total",
        translation_key="timer_total",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES,
    ),
    # Not yet understood – exposed raw as diagnostic entities.
    PauliSensorDescription(
        key="status",
        translation_key="status",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=str,
    ),
    PauliSensorDescription(
        key="setting_24f7",
        translation_key="setting_24f7",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=str,
    ),
    PauliSensorDescription(
        key="value_5244",
        translation_key="value_5244",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=str,
    ),
    PauliSensorDescription(
        key="value_a4fe",
        translation_key="value_a4fe",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=str,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PauliConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(PauliSensor(coordinator, d) for d in SENSORS)


class PauliSensor(PauliEntity, SensorEntity):
    entity_description: PauliSensorDescription

    @property
    def native_value(self) -> int | str | None:
        raw = self.raw_value
        return None if raw is None else self.entity_description.value_fn(raw)
