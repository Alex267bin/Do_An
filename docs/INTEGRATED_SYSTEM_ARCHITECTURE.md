# Integrated Driver Monitoring & Offline Navigation System

## 1. Purpose

Extend the existing Driver Monitoring System (DMS) with an ESP32 CYD companion device. The device will display locally stored map data and GPS position while receiving driver-state alerts from the existing MQTT infrastructure.

This is an incremental extension. Existing AI Engine, FastAPI backend, MySQL database, React frontend, alert engine, MQTT broker, and simulator are not replaced.

## 2. High-level architecture

```text
Camera
  |
  v
AI Engine (existing)
  | driver alert
  v
MQTT Broker (existing)
  | driver/alerts
  v
ESP32 CYD
  |-- TFT + Touch UI
  |-- GPS receiver (UART; hardware mapping TBD)
  |-- MicroSD map storage (SPI; hardware mapping TBD)
  |-- Offline map renderer
  |
  +-- driver/device/gps --> MQTT Broker --> Backend integration (later)

FastAPI / MySQL / React remain the existing central application.
```

## 3. ESP32 responsibilities

- Subscribe to driver alert messages over Wi-Fi/MQTT.
- Parse GPS NMEA data from a compatible UART receiver.
- Read pre-generated map tiles from MicroSD.
- Render only the tiles needed for the current viewport to conserve RAM.
- Present navigation and driver-monitoring status as separate UI pages.
- Publish GPS telemetry only after the payload contract and backend ingestion path are agreed.

## 4. Data flow

### Driver alert flow

1. AI Engine detects a driver state.
2. Existing application publishes the alert to MQTT.
3. ESP32 subscribes to the configured alert topic.
4. ESP32 validates the message and updates the alert panel.

### Offline map flow

1. Map data is prepared on a computer using a permitted OSM data source/workflow.
2. Map tiles are copied to MicroSD.
3. ESP32 reads tiles on demand.
4. GPS position is projected to map pixels and drawn as an overlay.

### GPS telemetry flow (planned)

1. GPS receiver supplies NMEA sentences to ESP32.
2. Firmware validates the fix and timestamps.
3. Firmware publishes a versioned GPS payload.
4. Backend ingestion and persistence are added in a later stage.

## 5. Firmware module boundaries

- `display`: LCD initialization and drawing primitives.
- `touch`: touch input and page navigation.
- `gps`: NMEA parsing and fix state.
- `maps`: tile addressing, cache, and rendering.
- `storage`: MicroSD mount and file access.
- `mqtt`: broker connection, subscriptions, and payload validation.
- `ui`: navigation, driver status, and diagnostics pages.

## 6. Resource constraints and design choices

- Do not load a full map region into RAM.
- Use a small tile cache and bounded JPEG decode buffers.
- Keep MQTT callbacks short; copy validated data into application state.
- Avoid blocking GPS reads, rendering, and network reconnection.
- Confirm the exact CYD board revision, display controller, touch controller, SD wiring, and available PSRAM before enabling hardware drivers.

## 7. Safety and failure behavior

- A missing GPS fix must be shown as unavailable; never display stale coordinates as current.
- Loss of Wi-Fi/MQTT must not disable local map viewing.
- Missing map tiles must show a clear "map data unavailable" state.
- DMS alerts on this prototype are informational and are not a certified vehicle safety system.
- The device must not encourage touch interaction while driving.

## 8. Incremental implementation plan

1. Establish a separate firmware branch and compileable serial-only skeleton.
2. Identify exact CYD hardware and test display/touch/SD independently.
3. Add GPS parsing and validate fix data.
4. Prepare a small offline map test area and render tiles.
5. Add MQTT alert subscription.
6. Add GPS telemetry/backend integration only after agreeing on the API and schema.
7. Integrate the pages and perform stationary bench testing.
