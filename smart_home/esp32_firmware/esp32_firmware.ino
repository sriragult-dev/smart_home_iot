#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Adafruit_Sensor.h>
#include <DHT.h>

// ---------------------------------------------------------------------------
// CONFIGURATION
// ---------------------------------------------------------------------------
const char* ssid = "YOUR_WIFI_SSID";          // Replace with your Wi-Fi name
const char* password = "YOUR_WIFI_PASSWORD";  // Replace with your Wi-Fi password
const char* serverUrl = "http://192.168.1.XX:5000"; // Replace with your laptop's IP address

// ---------------------------------------------------------------------------
// PIN DEFINITIONS
// ---------------------------------------------------------------------------
#define DHTPIN 4          // DHT11 data pin connected to GPIO 4
#define DHTTYPE DHT11     // DHT 11
DHT dht(DHTPIN, DHTTYPE);

// 3-Channel Relay Pins (Active LOW typically)
#define RELAY_LIGHT_PIN 17 // GPIO 17
#define RELAY_FAN_PIN   27 // GPIO 27
#define RELAY_AC_PIN    22 // GPIO 22

// Extra LED Pin (if you want to show connection status or use as an extra light)
#define STATUS_LED_PIN  2  // Built-in LED on most ESP32 boards

// ---------------------------------------------------------------------------
// TIMERS
// ---------------------------------------------------------------------------
unsigned long lastPollTime = 0;
const unsigned long pollInterval = 3000; // Poll server every 3 seconds

unsigned long lastSensorTime = 0;
const unsigned long sensorInterval = 10000; // Send temp/humidity every 10 seconds

void setup() {
  Serial.begin(115200);

  // Initialize Pins
  pinMode(RELAY_LIGHT_PIN, OUTPUT);
  pinMode(RELAY_FAN_PIN, OUTPUT);
  pinMode(RELAY_AC_PIN, OUTPUT);
  pinMode(STATUS_LED_PIN, OUTPUT);

  // Set relays to OFF initially (HIGH for Active LOW relays)
  digitalWrite(RELAY_LIGHT_PIN, HIGH);
  digitalWrite(RELAY_FAN_PIN, HIGH);
  digitalWrite(RELAY_AC_PIN, HIGH);
  digitalWrite(STATUS_LED_PIN, LOW); // LED off

  dht.begin();

  // Connect to Wi-Fi
  Serial.print("Connecting to Wi-Fi");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected to Wi-Fi!");
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP());
  
  // Turn on status LED to indicate Wi-Fi connection
  digitalWrite(STATUS_LED_PIN, HIGH);
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    auto now = millis();

    // 1. Fetch Relay States from Flask Server
    if (now - lastPollTime >= pollInterval) {
      lastPollTime = now;
      fetchRelayStates();
    }

    // 2. Read DHT11 and send to Flask Server
    if (now - lastSensorTime >= sensorInterval) {
      lastSensorTime = now;
      sendSensorData();
    }
  } else {
    // If Wi-Fi disconnects, turn off status LED and try to reconnect
    digitalWrite(STATUS_LED_PIN, LOW);
  }
}

// ---------------------------------------------------------------------------
// FUNCTIONS
// ---------------------------------------------------------------------------

void fetchRelayStates() {
  HTTPClient http;
  String url = String(serverUrl) + "/api/status";
  http.begin(url);
  int httpCode = http.GET();

  if (httpCode == 200) {
    String payload = http.getString();
    
    // Parse JSON
    JsonDocument doc;
    DeserializationError error = deserializeJson(doc, payload);

    if (!error) {
      bool lightState = doc["devices"]["light"];
      bool fanState   = doc["devices"]["fan"];
      bool acState    = doc["devices"]["ac"];

      // Update Relays (Active LOW: true = LOW, false = HIGH)
      digitalWrite(RELAY_LIGHT_PIN, lightState ? LOW : HIGH);
      digitalWrite(RELAY_FAN_PIN, fanState ? LOW : HIGH);
      digitalWrite(RELAY_AC_PIN, acState ? LOW : HIGH);

      Serial.println("Updated Relays:");
      Serial.printf("  Light: %s\n", lightState ? "ON" : "OFF");
      Serial.printf("  Fan:   %s\n", fanState ? "ON" : "OFF");
      Serial.printf("  AC:    %s\n", acState ? "ON" : "OFF");
    } else {
      Serial.print("deserializeJson() failed: ");
      Serial.println(error.c_str());
    }
  } else {
    Serial.printf("GET failed, error: %s\n", http.errorToString(httpCode).c_str());
  }
  http.end();
}

void sendSensorData() {
  float h = dht.readHumidity();
  float t = dht.readTemperature(); // Celsius

  if (isnan(h) || isnan(t)) {
    Serial.println("Failed to read from DHT sensor!");
    return;
  }

  Serial.printf("Sending DHT -> Temp: %.1fC, Humidity: %.1f%%\n", t, h);

  HTTPClient http;
  String url = String(serverUrl) + "/api/sensor";
  http.begin(url);
  http.addHeader("Content-Type", "application/json");

  // Create JSON payload
  JsonDocument doc;
  doc["room_temp"] = t;
  doc["room_humidity"] = h;
  
  String jsonPayload;
  serializeJson(doc, jsonPayload);

  int httpCode = http.POST(jsonPayload);
  
  if (httpCode > 0) {
    Serial.printf("POST Response: %d\n", httpCode);
  } else {
    Serial.printf("POST failed, error: %s\n", http.errorToString(httpCode).c_str());
  }
  http.end();
}
