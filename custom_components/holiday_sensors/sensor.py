"""Sensor platform for Holiday Sensors."""

from __future__ import annotations

from datetime import date, datetime

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import CONF_HOLIDAY_START, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the holiday countdown sensor."""
    async_add_entities([HolidayCountdownSensor(entry)])


class HolidayCountdownSensor(SensorEntity):
    """Display the time until departure in whole calendar days."""

    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_translation_key = "countdown"

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the countdown sensor."""
        self._entry = entry
        self.entity_id = "sensor.holiday_sensor_countdown"
        self._attr_unique_id = f"{entry.entry_id}_holiday_countdown"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="isimagan",
            model="Holiday Sensors",
            configuration_url="https://github.com/isimagan/HA-Holiday-sensors",
        )

    @property
    def _days_until_start(self) -> int:
        """Return the difference between departure and the local date."""
        start = date.fromisoformat(self._entry.data[CONF_HOLIDAY_START])
        return (start - dt_util.now().date()).days

    @property
    def available(self) -> bool:
        """Return whether departure is today or in the future."""
        return self._days_until_start >= 0

    @property
    def native_value(self) -> str | None:
        """Return the countdown as Norwegian text."""
        days = self._days_until_start
        if days < 0:
            return None
        if days == 0:
            return "I dag"
        return "1 dag" if days == 1 else f"{days} dager"

    async def async_added_to_hass(self) -> None:
        """Update the state when the local date changes."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_time_change(
                self.hass,
                self._handle_midnight,
                hour=0,
                minute=0,
                second=0,
            )
        )

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Opt in to in-place entity ID changes."""
        super().async_entity_id_changed(old_entity_id)

    @callback
    def _handle_midnight(self, now: datetime) -> None:
        """Write a fresh state at local midnight."""
        self.async_write_ha_state()
