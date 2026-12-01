"""Date calculations and storage for Holiday Sensors."""

from datetime import date, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_HOLIDAY_START, CONF_HOLIDAY_STOP


def number_of_days(entry: ConfigEntry) -> int:
    """Return the configured holiday length."""
    start = date.fromisoformat(entry.data[CONF_HOLIDAY_START])
    stop = date.fromisoformat(entry.data[CONF_HOLIDAY_STOP])
    return (stop - start).days


async def async_store_date(
    hass: HomeAssistant, entry: ConfigEntry, key: str, value: date
) -> None:
    """Store a date and reload all related entities."""
    data = dict(entry.data)
    data[key] = value.isoformat()
    if key == CONF_HOLIDAY_START:
        stop = date.fromisoformat(data[CONF_HOLIDAY_STOP])
        if stop <= value:
            data[CONF_HOLIDAY_STOP] = (value + timedelta(days=1)).isoformat()
    hass.config_entries.async_update_entry(entry, data=data)
    await hass.config_entries.async_reload(entry.entry_id)
