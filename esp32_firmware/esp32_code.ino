#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi Configuration
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Server Configuration
const char* serverUrl = "http://192.168.173.76:5000/predict";
const char* userEmail = "sirisampadha939184@gmail.com";

// Hardware pins from your diagram
#define PIN_BUZZER 2
#define PIN_LED 4
#define AD_PIN_VOLTAGE 34
#define AD_PIN_TEMP 35
#define AD_PIN_VIB 32

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);
  digitalWrite(PIN_LED, LOW);

  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi Connected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;

    // Simulation/Reading
    float voltage = analogRead(AD_PIN_VOLTAGE) * (3.3 / 4095.0);
    float temperature = (analogRead(AD_PIN_TEMP) * (3.3 / 4095.0)) * 100.0;
    float vibration = analogRead(AD_PIN_VIB) * (1.0 / 4095.0);
    float current = (analogRead(33) * (5.0 / 4095.0)); 

    // Prepare JSON payload
    StaticJsonDocument<300> doc;
    doc["voltage"] = voltage;
    doc["temperature"] = temperature;
    doc["vibration"] = vibration;
    doc["current"] = current;
    doc["email"] = userEmail; 
    doc["device_id"] = "ESP32_Device_Predictive";
    doc["timestamp"] = millis();

    String jsonPayload;
    serializeJson(doc, jsonPayload);

    // Send POST request
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    Serial.print("Sending Data to API: ");
    Serial.println(jsonPayload);

    int httpResponseCode = http.POST(jsonPayload);

    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.print("HTTP Response: ");
      Serial.println(response);

      StaticJsonDocument<200> resDoc;
      deserializeJson(resDoc, response);
      
      if (resDoc["prediction"] == 1) {
        Serial.println("!!! ALERT: FAILURE PREDICTED !!!");
        // Activate Hardware Alert
        digitalWrite(PIN_LED, HIGH);
        digitalWrite(PIN_BUZZER, HIGH);
        delay(1000); // Beep/Flash for 1 sec
        digitalWrite(PIN_BUZZER, LOW);
      } else {
        Serial.println("System Healthy");
        digitalWrite(PIN_LED, LOW);
        digitalWrite(PIN_BUZZER, LOW);
      }
    } else {
      Serial.print("Error code: ");
      Serial.println(httpResponseCode);
    }
    http.end();
  }
  delay(5000);
}
