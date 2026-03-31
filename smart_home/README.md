# IoT Smart Home Automation

**IoT-based Smart Home Automation using GPS Geofencing and Real-time Climate Control**

This project controls a smart home via Raspberry Pi based on the live GPS tracks of family members and outside weather conditions.

## Features
- **GPS Geofencing:** Auto-turns devices ON when a family member gets within 500m of home.
- **Auto Environment Control:** AC turns on automatically only if outside temp > 30°C (via OpenWeatherMap API).
- **Auto Switch Off:** When everyone leaves the 500m geofence, all devices automatically turn OFF.
- **Hybrid Control Dashboard:** Modern Dark/Light mode dashboard for viewing states, simulating/viewing sensor data, overriding devices, and configuring settings.

## Hardware Used (For Raspberry Pi Deployment)
- Raspberry Pi 3B+ / 4
- 3-Channel 5V Relay Module (Active LOW)
- DHT11 Temperature & Humidity Sensor

**Wiring List:**
- Light Relay: `GPIO 17` (BCM)
- Fan Relay: `GPIO 27` (BCM)
- AC Relay: `GPIO 22` (BCM)
- DHT11 Sensor: `GPIO 4` (BCM)

---

## How to Deploy on your Real Raspberry Pi 🍓

Currently, the project is configured to run in **Simulation Mode** so it can be tested on your Windows laptop. To run it on the real hardware:

### 1. Enable Hardware Code
Open `backend/devices.py` and remove the `#` comments in front of all the `RPi.GPIO` lines in the `setup_gpio()`, `set_device()`, and `cleanup_gpio()` functions.

### 2. Install Dependencies on Pi
Open the terminal on your Raspberry Pi:
```bash
sudo apt-get update
sudo apt-get install python3-pip
pip3 install -r backend/requirements.txt
```

### 3. Run the Server
```bash
cd backend
python3 app.py
```

### 4. Access the Dashboard
On your phone or laptop (connected to the same WiFi network as the server):
`http://<server-ip-address>:7860`

---

## How to use the Phone GPS Sender
- Open the dashboard on your laptop.
- Look at the "Phone GPS Sender" section to see the link (e.g., `http://192.168.1.10:7860/gps-sender`).
- Type that URL into your smartphone's web browser.
- Enter your name, allow location permissions, and press **Start Sending**.
- Your phone will ping the smart home every 10 seconds.

---

## Project Structure
- **/backend**: Python server logic (Flask, Geofencing, API).
- **/frontend**: HTML dashboard (templates) and static assets (CSS, JS).
- **/esp32_firmware**: Arduino/C++ code for ESP32 hardware client.
