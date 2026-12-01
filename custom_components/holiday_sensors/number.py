"""Number platform for Holiday Sensors."""

from __future__ import annotations

from datetime import date, timedelta

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_HOLIDAY_START, CONF_HOLIDAY_STOP, DOMAIN
from .dates import async_store_date, number_of_days


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the editable holiday duration."""
    async_add_entities([HolidayNumberOfDays(entry)])


class HolidayNumberOfDays(NumberEntity):
    """Edit the holiday stop date by setting its duration in days."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "number_of_days"
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 1
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "days"

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the holiday duration entity."""
        self._entry = entry
        self.entity_id = "number.holiday_sensor_number_of_days"
        self._attr_unique_id = f"{entry.entry_id}_holiday_number_of_days"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="isimagan",
            model="Holiday Sensors",
            configuration_url="https://github.com/isimagan/HA-Holiday-sensors",
        )

    @property
    def native_value(self) -> int:
        """Return the configured holiday duration in days."""
        return number_of_days(self._entry)

    @property
    def native_max_value(self) -> int:
        """Limit the duration to the latest representable stop date."""
        start = date.fromisoformat(self._entry.data[CONF_HOLIDAY_START])
        return (date.max - start).days

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Return the English unit label for the current value."""
        return {"pluralUnitName": "day" if self.native_value == 1 else "days"}

    async def async_set_native_value(self, value: float) -> None:
        """Set the stop date from the start date and the requested duration."""
        if not 1 <= value <= self.native_max_value or value != int(value):
            raise HomeAssistantError(
                "Holiday duration must be a valid whole number of days"
            )
        start = date.fromisoformat(self._entry.data[CONF_HOLIDAY_START])
        stop = start + timedelta(days=int(value))
        await async_store_date(self.hass, self._entry, CONF_HOLIDAY_STOP, stop)
