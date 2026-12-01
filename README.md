# Holiday Sensors for Home Assistant

Holiday Sensors is a Home Assistant integration for keeping track of a holiday period, the journey home, and useful day counters for automations.

## Entities

The integration creates:

- `date.holiday_sensor_start`: editable first day of the holiday
- `date.holiday_sensor_stop`: editable day of the journey home, with `numberOfDays` equal to the difference between the stop and start dates
- `number.holiday_sensor_number_of_days`: editable duration in whole days (minimum 1). It shows `stop - start`, and setting it updates `stop` to `start + duration`. Its unit is `days` and its `pluralUnitName` attribute is `day` at 1 and `days` otherwise.
- `time.holiday_sensor_time_home`: editable expected arrival time, with `homeDate` containing the home date and time as an ISO timestamp
- `binary_sensor.holiday_sensor_now`: on from the start date up to, but not including, the home date; unavailable after the home date
- `binary_sensor.holiday_sensor_lastday`: on only on the home date
- `sensor.holiday_sensor_countdown`: days until departure (`1 dag`, `2 dager`, and so on), `I dag` on the start date, and unavailable after the start date

The time entity also provides `homeToday`, which is true when the local date matches the date portion of `homeDate` and updates at local midnight.

The more-info dialog for `time.holiday_sensor_time_home` displays the localized home date below the time control.

`binary_sensor.holiday_sensor_now` provides `dayNumber`. It is 0 through the start date and equals `stop - start` after the start date. For a holiday starting Friday with a home date on Sunday, `dayNumber` is 0 on Friday and 2 on both Saturday and Sunday.

The detailed design and example automations are available in the [plan directory](plan/).

## Installation with HACS

Until the repository is included in the default HACS catalogue:

1. Open HACS in Home Assistant.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/isimagan/HA-Holiday-sensors`.
4. Select **Integration** as the category.
5. Download **Holiday Sensors** and restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration** and select **Holiday Sensors**.

## Configuration

During setup, choose:

- Departure date
- Home date
- Expected arrival time

The initial defaults are two days before today, one day before today, and `12:00:00`. The three values can be changed directly from their date and time entities or by opening Holiday Sensors under **Devices & services** and choosing **Configure**.

## Entity naming

Entity names are Start, Stop, Number of days, Time home, Now, Last day, and Countdown. New default entity IDs use the `holiday_sensor_` prefix. Known previous default IDs are migrated on setup, while custom IDs and occupied target IDs are preserved. Unique IDs remain unchanged. Review dashboards, automations, scripts, and templates that reference old entity IDs after upgrading; YAML references are not rewritten by this integration.
