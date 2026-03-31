# app.py — Flask REST API server for IoT Smart Home
# Run: python app.py
# Dashboard: http://localhost:5000

from flask import Flask, request, jsonify, render_template
import config
import devices
import gps
import weather
import time

try:
    import board
    import adafruit_dht
    # Initialize DHT11 sensor on GPIO 4
    dht_device = adafruit_dht.DHT11(getattr(board, f"D{config.DHT_PIN}"))
    IS_PI = True
except (ImportError, NotImplementedError):
    IS_PI = False
    dht_device = None

app = Flask(__name__, 
            template_folder="../frontend/templates", 
            static_folder="../frontend/static")

# ── Startup ──────────────────────────────────────────────────────────────────
devices.setup_gpio()

# ── Automation Logic ─────────────────────────────────────────────────────────
def run_automation():
    """Core automation: check geofence + weather → control devices."""
    home = gps.anyone_home()

    if not home:
        # Everyone has left — turn everything OFF
        devices.set_device("light", False)
        devices.set_device("fan",   False)
        devices.set_device("ac",    False)
        reason = "All members outside geofence"
    else:
        # Someone is home — turn ON light and fan
        devices.set_device("light", True)
        devices.set_device("fan",   True)
        # AC only if it's hot outside
        hot = weather.is_hot_outside()
        devices.set_device("ac", hot)
        reason = f"Member(s) home. Outside temp {'exceeds' if hot else 'below'} {config.TEMP_THRESHOLD}°C"

    print(f"[AUTO] {reason}")
    return {
        "triggered": True,
        "anyone_home": home,
        "devices": devices.get_all_states(),
        "reason": reason
    }

# ── API Endpoints ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/gps-sender")
def gps_sender():
    return render_template("gps_sender.html")

@app.route("/favicon.ico")
def favicon():
    import os
    from flask import send_from_directory
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.svg', mimetype='image/svg+xml')

# POST /api/gps — Receive GPS from phone
@app.route("/api/gps", methods=["POST"])
def api_gps():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    lat  = data.get("lat")
    lon  = data.get("lon")

    if not name or lat is None or lon is None:
        return jsonify({"error": "Missing name, lat, or lon"}), 400

    try:
        lat = float(lat)
        lon = float(lon)
    except ValueError:
        return jsonify({"error": "lat and lon must be numbers"}), 400

    inside = gps.update_position(name, lat, lon)
    result = run_automation()
    return jsonify({
        "member": name,
        "lat": lat,
        "lon": lon,
        "inside_geofence": inside,
        "automation": result
    })

# GET /api/weather — Live outside weather
@app.route("/api/weather", methods=["GET"])
def api_weather():
    return jsonify(weather.get_weather())

# GET /api/sensor — Room temp & humidity (manual input / simulated or DHT11)
@app.route("/api/sensor", methods=["GET"])
def api_sensor():
    if IS_PI and dht_device:
        try:
            # Try to read values from hardware
            temp = dht_device.temperature
            humidity = dht_device.humidity
            if temp is not None and humidity is not None:
                config.SIMULATED_ROOM_TEMP = temp
                config.SIMULATED_ROOM_HUMIDITY = humidity
                return jsonify({
                    "room_temp": temp,
                    "room_humidity": humidity,
                    "source": "dht11"
                })
        except RuntimeError as error:
            # Errors happen fairly often, DHT's are hard to read
            print(f"[DHT11] error reading sensor: {error.args[0]}")
            time.sleep(2.0)
        except Exception as error:
            dht_device.exit()
            raise error

    # Fallback to simulated/cached values
    return jsonify({
        "room_temp":     config.SIMULATED_ROOM_TEMP,
        "room_humidity": config.SIMULATED_ROOM_HUMIDITY,
        "source":        "simulated"
    })

# POST /api/sensor — Update simulated sensor values from dashboard
@app.route("/api/sensor", methods=["POST"])
def api_sensor_update():
    data = request.get_json(silent=True) or {}
    try:
        if data.get("room_temp") is not None:
            config.SIMULATED_ROOM_TEMP = float(data["room_temp"])
        if data.get("room_humidity") is not None:
            config.SIMULATED_ROOM_HUMIDITY = float(data["room_humidity"])
        return jsonify({
            "success": True,
            "room_temp": config.SIMULATED_ROOM_TEMP,
            "room_humidity": config.SIMULATED_ROOM_HUMIDITY
        })
    except ValueError:
        return jsonify({"error": "Invalid values"}), 400

# GET /api/status — Full system status snapshot
@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "devices":     devices.get_all_states(),
        "weather":     weather.get_weather(),
        "sensor":      {"room_temp": config.SIMULATED_ROOM_TEMP, "room_humidity": config.SIMULATED_ROOM_HUMIDITY},
        "gps":         gps.get_all_positions(),
        "gps_summary": gps.get_member_count(),
        "anyone_home": gps.anyone_home(),
        "home": {
            "lat":            config.HOME_LAT,
            "lon":            config.HOME_LON,
            "city":           config.WEATHER_CITY,
            "radius":         config.GEOFENCE_RADIUS_KM,
            "temp_threshold": config.TEMP_THRESHOLD
        }
    })

# POST /api/light — Manual control
@app.route("/api/light", methods=["POST"])
def api_light():
    data = request.get_json(silent=True) or {}
    state = data.get("state")
    if state is None:
        return jsonify({"error": "Missing state (true/false)"}), 400
    devices.set_device("light", bool(state))
    return jsonify({"light": devices.get_state("light")})

# POST /api/fan — Manual control
@app.route("/api/fan", methods=["POST"])
def api_fan():
    data = request.get_json(silent=True) or {}
    state = data.get("state")
    if state is None:
        return jsonify({"error": "Missing state (true/false)"}), 400
    devices.set_device("fan", bool(state))
    return jsonify({"fan": devices.get_state("fan")})

# POST /api/ac — Manual control
@app.route("/api/ac", methods=["POST"])
def api_ac():
    data = request.get_json(silent=True) or {}
    state = data.get("state")
    if state is None:
        return jsonify({"error": "Missing state (true/false)"}), 400
    devices.set_device("ac", bool(state))
    return jsonify({"ac": devices.get_state("ac")})

# POST /api/automate — Manually trigger full automation logic
@app.route("/api/automate", methods=["POST"])
def api_automate():
    result = run_automation()
    return jsonify(result)

# POST /api/settings — Update home location & city from dashboard
@app.route("/api/settings", methods=["POST"])
def api_settings():
    data = request.get_json(silent=True) or {}
    try:
        if data.get("home_lat") is not None:
            config.HOME_LAT = float(data["home_lat"])
        if data.get("home_lon") is not None:
            config.HOME_LON = float(data["home_lon"])
        if data.get("city"):
            config.WEATHER_CITY = str(data["city"]).strip()
            weather.invalidate_cache()
        if data.get("temp_threshold") is not None:
            config.TEMP_THRESHOLD = float(data["temp_threshold"])
        return jsonify({
            "success": True,
            "home_lat":       config.HOME_LAT,
            "home_lon":       config.HOME_LON,
            "city":           config.WEATHER_CITY,
            "temp_threshold": config.TEMP_THRESHOLD
        })
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  IoT Smart Home Server — Running on http://0.0.0.0:7860")
    print("  Dashboard : http://localhost:7860")
    print("  GPS Sender: http://localhost:7860/gps-sender")
    print("=" * 55)
    app.run(host="0.0.0.0", port=7860, debug=False)
