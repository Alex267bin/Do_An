# ESP32 MQTT Integration Contract

Status: initial proposal; verify against the current publisher and simulator before enabling firmware subscriptions.

## Broker connection

The ESP32 connects to the same Mosquitto broker used by the existing application. Do not hard-code credentials or broker addresses in source control. Use a local, untracked secrets header or build-time environment variables.

## Driver alerts

- Proposed topic: `driver/alerts` (existing topic identified in the project review).
- Direction: application -> ESP32.
- The firmware must treat the payload as untrusted input.
- The exact JSON field names and examples must be confirmed from the existing AI publisher before implementing the parser.
- Unknown states, malformed JSON, and oversized payloads must be ignored safely and surfaced in diagnostics.

Expected semantic states currently described by the project:
- `NORMAL`
- `DISTRACTED`
- `DROWSY`

These are semantic labels, not yet a guaranteed wire-format schema.

## GPS telemetry

- Proposed topic: `driver/device/gps`.
- Direction: ESP32 -> broker.
- Publication is deferred until the backend ingestion contract is implemented.

Proposed versioned payload:

```json
{
  "schema_version": 1,
  "device_id": "CYD_001",
  "latitude": 10.762622,
  "longitude": 106.660172,
  "speed_kmh": 35.5,
  "satellites": 8,
  "gps_valid": true,
  "timestamp": "2026-01-01T00:00:00Z"
}
```

Rules:
- Only publish coordinates when a valid GPS fix exists.
- Use `null` or omit unavailable measurements; do not substitute zero.
- Validate latitude (-90..90), longitude (-180..180), and non-negative speed.
- Do not assume the backend stores this event until a matching endpoint and database model exist.

## Availability and reconnect

- MQTT is an optional online feature; offline maps must remain usable without it.
- Use a unique client ID per device.
- Reconnect with bounded backoff.
- Do not publish retained GPS coordinates as if they were live.
- Avoid exposing credentials in logs or commits.

## Before implementation

Inspect the actual publisher and simulator payloads in the target branch. Update this document to match the existing wire format rather than changing existing producers unnecessarily.
