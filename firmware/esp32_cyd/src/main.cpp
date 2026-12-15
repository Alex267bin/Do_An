#include <Arduino.h>

static constexpr uint32_t SERIAL_BAUD = 115200;

void setup() {
    Serial.begin(SERIAL_BAUD);
    delay(300);

    Serial.println();
    Serial.println("========================================");
    Serial.println("Do_An - ESP32 CYD Integration Firmware");
    Serial.println("Stage 1: serial-only hardware scaffold");
    Serial.println("Display / touch / SD / GPS / MQTT: pending");
    Serial.println("========================================");
}

void loop() {
    static uint32_t last_report_ms = 0;
    const uint32_t now = millis();

    if (now - last_report_ms >= 5000) {
        last_report_ms = now;
        Serial.printf("[CYD] firmware alive | uptime=%lu ms\n",
                      static_cast<unsigned long>(now));
    }

    delay(10);
}
