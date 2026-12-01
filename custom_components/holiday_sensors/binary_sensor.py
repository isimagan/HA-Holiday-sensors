"""Binary sensor platform for Holiday Sensors."""

from __future__ import annotations

from datetime import date, datetime

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import CONF_HOLIDAY_START, CONF_HOLIDAY_STOP, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the holiday binary sensors."""
    async_add_entities([HolidayNowBinarySensor(entry), HolidayLastDayBinarySensor(entry)])


class HolidayBinarySensor(BinarySensorEntity):
    """Base class for binary sensors that update at local midnight."""

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, entry: ConfigEntry, key: str) -> None:
        """Initialize the holiday binary sensor."""
        self._entry = entry
        self.entity_id = f"binary_sensor.holiday_sensor_{key}"
        self._attr_unique_id = f"{entry.entry_id}_holiday_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="isimagan",
            model="Holiday Sensors",
            configuration_url="https://github.com/isimagan/HA-Holiday-sensors",
        )

    @property
    def _stop(self) -> date:
        """Return the configured holiday stop date."""
        return date.fromisoformat(self._entry.data[CONF_HOLIDAY_STOP])

    @property
    def _today(self) -> date:
        """Return today's date in Home Assistant's time zone."""
        return dt_util.now().date()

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


class HolidayNowBinarySensor(HolidayBinarySensor):
    """Whether today falls within the configured holiday period."""

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the current-holiday sensor."""
        super().__init__(entry, "now")

    @property
    def _start(self) -> date:
        """Return the configured holiday start date."""
        return date.fromisoformat(self._entry.data[CONF_HOLIDAY_START])

    @property
    def available(self) -> bool:
        """Return whether the holiday has not ended."""
        return self._today <= self._stop

    @property
    def is_on(self) -> bool:
        """Return whether the holiday is active."""
        return self._start <= self._today < self._stop

    @property
    def icon(self) -> str:
        """Return an icon matching the current state."""
        return "mdi:weather-sunny" if self.is_on else "mdi:weather-sunny-off"

    @property
    def extra_state_attributes(self) -> dict[str, int]:
        """Return zero through departure, then the configured holiday length."""
        start = self._start
        return {"dayNumber": 0 if self._today <= start else (self._stop - start).days}


class HolidayLastDayBinarySensor(HolidayBinarySensor):
    """Whether today is the configured home date."""

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the last-day sensor."""
        super().__init__(entry, "lastday")

    @property
    def is_on(self) -> bool:
        """Return whether today is the home date."""
        return self._today == self._stop

    @property
    def icon(self) -> str:
        """Return an icon matching the current state."""
        return "mdi:airplane-clock" if self.is_on else "mdi:alarm-off"
