# IoT-Enabled Smart Agriculture Monitoring System
ESP32 reads soil moisture, temperature, humidity and light, switches an irrigation pump, and publishes JSON over MQTT.

![Simulated dashboard](output/dashboard.png)

> The output above is **simulated** in Python. The firmware has not been tested on hardware.

## Run the simulation
    pip install matplotlib
    python simulator/simulate.py

## Hardware wiring
| Part | ESP32 |
|---|---|
| Capacitive soil sensor AO | GPIO 34 (VCC 3.3 V) |
| LDR voltage divider | GPIO 35 |
| DHT22 data (10k pull-up to 3.3 V) | GPIO 4 |
| Relay IN | GPIO 25 |

Power the pump from its own supply through the relay, never from the ESP32.
Libraries: PubSubClient, DHT sensor library.

## Logic
Pump ON below 35 % moisture, OFF above 60 % (hysteresis prevents rapid switching).

## Future work
Node-RED dashboard, weather-based skipping, solar power, LoRa.

## Web app
Open `smart-farm-app.html` in a browser and press Start. It uses simulated data.
