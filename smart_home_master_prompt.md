# IoT Smart Home — Master Project Prompt

## Project Title
**IoT-based Smart Home Automation using GPS Geofencing and Real-time Climate Control**

---

## Project Overview

Build a smart home automation system using a **Raspberry Pi** as the central controller. The system tracks the GPS location of multiple family members' phones in real time. When anyone enters a defined home geofence (500m radius), it automatically turns ON the lights, fan, and AC. When everyone leaves, all devices turn OFF. The AC is smart — it only switches ON if the outside temperature (from a live weather API) exceeds 30°C. A simple web dashboard served from the Pi shows live device status and allows manual control from any phone on the same WiFi network.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Hardware controller | Raspberry Pi 3B+ or 4 |
| Device switching | 3-channel 5V relay module (GPIO 17, 27, 22) |
| Room sensing | DHT11 temperature and humidity sensor (GPIO 4) |
| Backend / API | Python 3 + Flask REST API |
| GPS input | Phone browser → POST /api/gps |
| Weather data | OpenWeatherMap API (free tier) |
| Frontend dashboard | Plain HTML + CSS + JavaScript (fetch API) |
| Geofence logic | Haversine formula in Python |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/gps | Receives GPS coordinates from phone (name, lat, lon) |
| GET | /api/weather | Returns live outside temp, humidity, condition |
| GET | /api/sensor | Returns DHT11 room temp and humidity |
| GET | /api/status | Returns all device states + weather + GPS summary |
| POST | /api/light | Turns light ON or OFF — body: {"state": true/false} |
| POST | /api/fan | Turns fan ON or OFF — body: {"state": true/false} |
| POST | /api/ac | Turns AC ON or OFF — body: {"state": true/false} |
| POST | /api/automate | Manually triggers the full automation logic |

---

## Automation Rules (if/else logic)

```
If NO family member is within 500m of home:
    → Turn OFF light, fan, AC

If ANY family member is within 500m of home:
    → Turn ON light
    → Turn ON fan
    → If outside temperature > 30°C: Turn ON AC
    → Else: Turn OFF AC
```

The automation fires automatically on every GPS update received via POST /api/gps.

---

## Project File Structure

```
smart_home/
├── app.py              ← Flask server + all API endpoints + automation logic
├── devices.py          ← RPi.GPIO relay control (set_device, get_state)
├── weather.py          ← OpenWeatherMap API fetch
├── gps.py              ← Stores latest GPS per member + Haversine geofence check
├── config.py           ← Home lat/lon, API key, city, GPIO pins, temp threshold
└── templates/
    ├── dashboard.html  ← Web dashboard (auto-refreshes every 5 seconds)
    └── gps_sender.html ← Phone page that sends GPS to /api/gps
```

---

## Hardware Connections

| Component | Pi GPIO Pin |
|---|---|
| Light relay | GPIO 17 (BCM) |
| Fan relay | GPIO 27 (BCM) |
| AC relay | GPIO 22 (BCM) |
| DHT11 data pin | GPIO 4 (BCM) |
| Relay module VCC | 5V pin |
| Relay module GND | GND pin |
| DHT11 VCC | 3.3V pin |
| DHT11 GND | GND pin |

Note: Relay module is active LOW — GPIO.LOW = device ON, GPIO.HIGH = device OFF.

---

## How to Run

```bash
# Install dependencies
pip install flask requests Adafruit_DHT RPi.GPIO

# Run the server
python app.py

# Access dashboard from any device on the same WiFi
http://<raspberry-pi-ip>:5000
```

---

## config.py Values to Set

```python
HOME_LAT = 13.0827          # Your home latitude
HOME_LON = 80.2707          # Your home longitude
GEOFENCE_RADIUS_KM = 0.5    # 500 metres
WEATHER_API_KEY = "your_openweathermap_free_api_key"
WEATHER_CITY = "Chennai"
TEMP_THRESHOLD = 30         # Celsius — AC turns ON above this
LIGHT_PIN = 17
FAN_PIN   = 27
AC_PIN    = 22
DHT_PIN   = 4
```

---

## Viva Key Points

1. **Geofencing** — A virtual 500m boundary around home coordinates. Distance calculated using the Haversine formula on GPS lat/lon values.
2. **Why Raspberry Pi** — Acts as both local IoT server (Flask) and GPIO hardware controller. Runs 24/7 on low power.
3. **Why REST API architecture** — All components (phone, dashboard, devices) communicate via HTTP endpoints. Clean separation of concerns, easy to test with Postman.
4. **Real-time aspect** — GPS updates every 10 seconds from phone. Weather refreshes every 5 minutes. Device relay responds in under 1 second.
5. **Cloud + local hybrid** — OpenWeatherMap runs on cloud (free API). Everything else (Flask, GPIO, dashboard) runs locally on Pi. Works even if internet goes down for device control.
6. **Multi-user GPS** — Each family member's phone posts to /api/gps with their name. The system keeps the latest position for each person and checks if ANY of them is home.

---

## Use This Prompt With Any AI Tool

Paste the section below when asking an AI to help with any part of this project:

---

> I am building an IoT smart home mini project for college using Raspberry Pi. The system uses GPS geofencing — when my phone (or family member's phone) comes within 500m of home, it automatically turns ON lights, fan, and AC using a 3-channel relay module connected to Raspberry Pi GPIO pins. The AC only turns ON if outside temperature from OpenWeatherMap API is above 30°C. When everyone leaves the geofence, all devices turn OFF. The backend is a Python Flask REST API running on the Pi with these endpoints: POST /api/gps, GET /api/weather, GET /api/sensor, GET /api/status, POST /api/light, POST /api/fan, POST /api/ac, POST /api/automate. The dashboard is a plain HTML page served from Flask that auto-refreshes every 5 seconds and shows live status plus manual override buttons. DHT11 sensor on GPIO 4 reads room temperature and humidity. Relays are on GPIO 17 (light), 27 (fan), 22 (AC) and are active LOW.

---
