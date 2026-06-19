/*
 * Project: Smart Campus Monitoring System - Node V1
 * Course: Internet of Things (0135448)
 * Instructor: Dr. Akram Fatayer, ZUJ
 * 
 * Description: 
 * This is the fully integrated code from Labs 2-4. It reads temperature 
 * and humidity from a DHT22 sensor and transmits the data to a ThingSpeak 
 * cloud channel using HTTP GET requests over Wi-Fi.
 * 
 * Key Features:
 * - Non-blocking sensor reading using millis()
 * - Non-blocking Wi-Fi reconnection logic
 * - Data validation (isnan) to prevent garbage data
 */

// ---------------------------------------------------------
// 1. LIBRARIES
// ---------------------------------------------------------
#include <WiFi.h>         // Core ESP32 Wi-Fi library
#include <HTTPClient.h>   // Library for making HTTP GET/POST requests
#include <DHT.h>          // Adafruit Unified Sensor Library for DHT

// ---------------------------------------------------------
// 2. HARDWARE DEFINITIONS
// ---------------------------------------------------------
#define DHTPIN 2          // GPIO pin connected to the DHT22 DATA pin
#define DHTTYPE DHT22     // Specify the sensor type (DHT22/AM2302)

// Instantiate the DHT sensor object
DHT dht(DHTPIN, DHTTYPE);

// ---------------------------------------------------------
// 3. NETWORK & CLOUD CREDENTIALS
// ---------------------------------------------------------
// Replace these with your physical classroom Wi-Fi details
const char* ssid = "Fatayer_2.4GHz";
const char* password = "YaoYao1997";

// ThingSpeak API Details
String serverName = "http://api.thingspeak.com/update";
String apiKey = "OHZ013X4OMVD5HO4"; // PASTE YOUR THINGSPEAK WRITE API KEY HERE

// ---------------------------------------------------------
// 4. TIMING VARIABLES (For Non-Blocking Logic)
// ---------------------------------------------------------
unsigned long lastReadTime = 0;       // Tracks the last time we sent data to ThingSpeak
unsigned long lastWifiCheck = 0;      // Tracks the last time we checked the Wi-Fi connection

// Intervals (in milliseconds)
const long sensorInterval = 15000;    // 15 seconds (ThingSpeak free tier limit)
const long wifiCheckInterval = 10000; // 10 seconds between Wi-Fi health checks

// ---------------------------------------------------------
// 5. SETUP FUNCTION (Runs once at startup)
// ---------------------------------------------------------
void setup() {
  // Initialize serial communication for debugging
  Serial.begin(115200);
  
  // Initialize the DHT sensor hardware
  dht.begin();
  
  Serial.println("\n=================================");
  Serial.println("Smart Campus Node V1 Initializing");
  Serial.println("=================================");
  
  // Initiate Wi-Fi Connection
  Serial.print("Connecting to Wi-Fi: ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);
  
  // Wait Loop (Blocking during initial setup is acceptable)
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  // Success & IP Address
  Serial.println("\nWi-Fi Connected successfully!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
  Serial.println("Starting data pipeline...\n");
}

// ---------------------------------------------------------
// 6. MAIN LOOP (Runs continuously)
// ---------------------------------------------------------
void loop() {
  // Capture the current time once per loop iteration
  unsigned long currentTime = millis();
  
  // =========================================================
  // TASK A: NON-BLOCKING WI-FI RECONNECTION
  // =========================================================
  // Check Wi-Fi status every 10 seconds
  if (currentTime - lastWifiCheck >= wifiCheckInterval) {
    
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println("WARNING: Wi-Fi connection lost. Attempting to reconnect...");
      WiFi.disconnect();
      WiFi.reconnect();
    }
    
    // Update the timer
    lastWifiCheck = currentTime;
  }

  // =========================================================
  // TASK B: SENSOR READING & CLOUD TRANSMISSION
  // =========================================================
  // Read sensor and send data every 15 seconds
  if (currentTime - lastReadTime >= sensorInterval) {
    
    // 1. Read Data
    float temperature = dht.readTemperature();  
    float humidity = dht.readHumidity();        
    
    // 2. Data Validation (Error Checking)
    // If the sensor disconnects, it returns NaN (Not a Number).
    // We MUST catch this to prevent feeding garbage data to the cloud.
    if (isnan(temperature) || isnan(humidity)) {
      Serial.println("ERROR: Sensor read failure! Check wiring.");
      return; // Exit this block early, try again next time
    }
    
    // Print valid data to Serial Monitor
    Serial.print("Temp: "); 
    Serial.print(temperature);
    Serial.print(" °C | Hum: "); 
    Serial.print(humidity); 
    Serial.println(" %");
    
    // 3. Cloud Transmission
    // Only attempt to send if Wi-Fi is currently connected
    if(WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      
      // Construct the API URL with your key and sensor values
      // Example: http://api.thingspeak.com/update?api_key=XYZ&field1=24.5&field2=45.2
      String serverPath = serverName + "?api_key=" + apiKey + 
                          "&field1=" + String(temperature) + 
                          "&field2=" + String(humidity);
      
      // Initialize connection and send GET request
      http.begin(serverPath.c_str());
      int httpResponseCode = http.GET();
      
      // Check the response code (200 = OK)
      if (httpResponseCode > 0) {
        Serial.print("SUCCESS: Data sent to ThingSpeak. HTTP Code: ");
        Serial.println(httpResponseCode); 
      } else {
        Serial.print("FAILED: Error sending data. HTTP Code: ");
        Serial.println(httpResponseCode);
      }
      
      // Free resources
      http.end();
    } else {
      Serial.println("SKIPPED: Wi-Fi Disconnected. Cannot send data to cloud.");
    }
    
    // Update the timer
    lastReadTime = currentTime;
  }
  
  // Other code can run here without being blocked!
}
