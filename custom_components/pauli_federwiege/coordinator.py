"""Bluetooth coordinator for the Pauli & Co motor (read-only)."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from typing import TYPE_CHECKING

from bleak import BleakClient
from bleak.backends.characteristic import BleakGATTCharacteristic
from bleak.exc import BleakError
from bleak_retry_connector import (
    BleakClientWithServiceCache,
    establish_connection,
)

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CHARACTERISTICS,
    DEVICE_INFO_CHARACTERISTICS,
    DOMAIN,
    NOTIFY_KEYS,
    REFRESH_AFTER_WRITE,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)


def decode(raw: bytes | bytearray) -> str:
    """The motor sends plain ASCII text such as b'100'."""
    return bytes(raw).decode("ascii", errors="replace").strip("\x00 \r\n")


class PauliCoordinator(DataUpdateCoordinator[dict[str, str]]):
    """Keeps (or periodically opens) the BLE connection and holds raw values.

    keep_connected=True: one persistent connection, live updates via
        notifications, plus a full read every scan_interval.
    keep_connected=False: connect, read everything, disconnect – leaves the
        motor free for the Pauli app most of the time.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        *,
        address: str,
        keep_connected: bool,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {address}",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.address = address
        self.keep_connected = keep_connected
        self.device_meta: dict[str, str] = {}
        self._client: BleakClient | None = None
        self._lock = asyncio.Lock()
        self._expected_disconnect = False

    # ------------------------------------------------------------------ update
    async def _async_update_data(self) -> dict[str, str]:
        async with self._lock:
            try:
                client = await self._async_ensure_connected()
                values = dict(self.data or {})
                for key, uuid in CHARACTERISTICS.items():
                    try:
                        values[key] = decode(await client.read_gatt_char(uuid))
                    except BleakError as err:
                        _LOGGER.debug("Reading %s (%s) failed: %s", key, uuid, err)
            except (BleakError, TimeoutError) as err:
                await self._async_disconnect_locked()
                raise UpdateFailed(f"Bluetooth-Fehler: {err}") from err
            finally:
                if not self.keep_connected:
                    await self._async_disconnect_locked()
        _LOGGER.debug("Values from %s: %s", self.address, values)
        return values

    async def _async_ensure_connected(self) -> BleakClient:
        if self._client is not None and self._client.is_connected:
            return self._client

        ble_device = bluetooth.async_ble_device_from_address(
            self.hass, self.address, connectable=True
        )
        if ble_device is None:
            raise UpdateFailed(
                f"Motor {self.address} ist nicht in Reichweite eines verbindbaren "
                "Bluetooth-Adapters/Proxys (ausgeschaltet oder von der App belegt?)"
            )

        client = await establish_connection(
            BleakClientWithServiceCache,
            ble_device,
            ble_device.name or self.address,
            disconnected_callback=self._on_disconnect,
            max_attempts=3,
        )
        self._client = client
        self._expected_disconnect = False

        if not self.device_meta:
            for key, uuid in DEVICE_INFO_CHARACTERISTICS.items():
                try:
                    self.device_meta[key] = decode(await client.read_gatt_char(uuid))
                except BleakError as err:
                    _LOGGER.debug("Reading device info %s failed: %s", key, err)

        if self.keep_connected:
            for key in NOTIFY_KEYS:
                try:
                    await client.start_notify(CHARACTERISTICS[key], self._notify_handler(key))
                except BleakError as err:
                    # e.g. 600441c1 has no CCCD on firmware 2.5 but still notifies
                    _LOGGER.debug("Subscribing to %s failed: %s", key, err)
        return client

    def _notify_handler(self, key: str):
        @callback
        def _handle(_char: BleakGATTCharacteristic, data: bytearray) -> None:
            value = decode(data)
            _LOGGER.debug("Notification %s = %r", key, value)
            if self.data is None or self.data.get(key) != value:
                self.async_set_updated_data({**(self.data or {}), key: value})

        return _handle

    # ------------------------------------------------------------------ write
    async def async_write(self, key: str, value: str) -> None:
        """Write an ASCII value to one characteristic, then re-read soon."""
        uuid = CHARACTERISTICS[key]
        async with self._lock:
            try:
                client = await self._async_ensure_connected()
                await client.write_gatt_char(uuid, value.encode("ascii"), response=True)
                _LOGGER.debug("Wrote %s = %r", key, value)
            except (BleakError, TimeoutError) as err:
                await self._async_disconnect_locked()
                raise HomeAssistantError(
                    f"Federwiege nicht erreichbar ({key} = {value}): {err}"
                ) from err
            finally:
                if not self.keep_connected:
                    await self._async_disconnect_locked()
        # optimistic update, the real value follows with the next read
        self.async_set_updated_data({**(self.data or {}), key: value})
        self.config_entry.async_create_background_task(
            self.hass, self._async_delayed_refresh(), f"{DOMAIN} refresh after write"
        )

    async def _async_delayed_refresh(self) -> None:
        await asyncio.sleep(REFRESH_AFTER_WRITE)
        await self.async_request_refresh()

    # -------------------------------------------------------------- disconnect
    @callback
    def _on_disconnect(self, _client: BleakClient) -> None:
        self._client = None
        if self._expected_disconnect:
            return
        _LOGGER.debug("Motor %s disconnected unexpectedly", self.address)
        if self.keep_connected:
            # reconnect soon; the debouncer keeps this from looping too fast
            self.hass.async_create_task(self.async_request_refresh())

    async def _async_disconnect_locked(self) -> None:
        client, self._client = self._client, None
        if client is None:
            return
        self._expected_disconnect = True
        try:
            await client.disconnect()
        except BleakError as err:
            _LOGGER.debug("Disconnect failed: %s", err)

    async def async_disconnect(self) -> None:
        """Drop the connection (used on unload)."""
        self.keep_connected = False
        async with self._lock:
            await self._async_disconnect_locked()
