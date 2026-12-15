# ESP32 CYD Hardware Setup Checklist

This document deliberately avoids assigning GPIO pins until the exact board revision is confirmed.

## What is currently visible

The supplied photos show an ESP32 CYD-style 2.8-inch TFT board running a menu firmware with Wi-Fi and GPS menu entries. A GPS baud-rate selection screen is also visible. This proves that the current firmware exposes GPS-related menu settings; it does not prove that a GPS receiver is connected or has a valid satellite fix.

## Identify before wiring

Record the following from the PCB silkscreen, product listing, or schematic:

- Exact board model/revision (for example, the full 2432S028R variant if applicable).
- ESP32 module marking and whether PSRAM is fitted.
- TFT controller and resolution.
- Touch controller and SPI wiring.
- MicroSD interface and shared SPI pins.
- Available free GPIOs and UART routing.
- Power requirements and logic voltage of the GPS module.

## Bench test order

1. Preserve and back up the currently working firmware if its source is available.
2. Test USB serial upload and serial monitor without changing display settings.
3. Identify display/touch driver and verify touch coordinates.
4. Test MicroSD read-only with a known test file.
5. Connect GPS only after confirming the board pinout and module voltage/logic levels.
6. Verify NMEA output and a valid outdoor fix before integrating maps.
7. Add Wi-Fi/MQTT after the local peripherals work independently.

## GPS UART notes

- GPS TX connects to ESP32 UART RX; GPS RX connects to ESP32 UART TX only if configuration is needed.
- Common GPS modules often default to 9600 baud, but verify the exact module and its configuration.
- Confirm voltage compatibility. ESP32 GPIO is 3.3 V logic; do not apply 5 V logic to an ESP32 input.
- A baud-rate menu is a configuration control, not evidence of a GPS fix.

## MicroSD notes

- Use a known-good card formatted with a filesystem supported by the selected library.
- Begin with read-only file listing and a small text file.
- Determine whether the SD interface shares SPI pins with the display/touch before selecting libraries or pin assignments.

## Do not do yet

- Do not wire GPS using an assumed GPIO map.
- Do not overwrite the current working firmware.
- Do not run a bulk tile download from the public OpenStreetMap tile server.
