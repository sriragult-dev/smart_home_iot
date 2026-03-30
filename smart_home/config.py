# config.py — Central configuration for Smart Home project
# These defaults can be updated via the dashboard settings panel

HOME_LAT = 13.0827          # Default home latitude (Chennai)
HOME_LON = 80.2707          # Default home longitude (Chennai)
GEOFENCE_RADIUS_KM = 0.5    # 500 metres geofence radius

WEATHER_API_KEY = "b179602112ca3be56c2b8bb76905fe23"
WEATHER_CITY = "Chennai"    # Default city (user can change via dashboard)

TEMP_THRESHOLD = 30         # Celsius — AC turns ON above this

# GPIO Pins (BCM mode) — used on real Raspberry Pi
LIGHT_PIN = 17
FAN_PIN   = 27
AC_PIN    = 22
DHT_PIN   = 4

# Simulated sensor values (updated via dashboard settings on Windows)
SIMULATED_ROOM_TEMP = 28.0      # °C
SIMULATED_ROOM_HUMIDITY = 60.0  # %
