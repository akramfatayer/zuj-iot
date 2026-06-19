# Lab 4: The Network – Connecting to Wi-Fi and ThingSpeak

**Course:** Internet of Things (0135448)  
**Instructor:** Dr. Akram Fatayer (a.fatayer@zuj.edu.jo)  
**Topic:** 4 (Block 3: The Network)  
**Lab Duration:** 90 minutes  
**Points:** 100 points  

---

## 1. Learning Objectives

By the end of this lab, you will be able to:
- Connect an ESP32 microcontroller to a Wi-Fi network using the `WiFi.h` library.
- Create and configure a ThingSpeak cloud channel to receive time-series data.
- Transmit DHT22 sensor data to the cloud using HTTP GET requests.
- Implement non-blocking network reconnection logic to ensure data pipeline reliability.

---

## 2. Project Context: Smart Campus Monitoring System

In Block 2 (Topic 3), you successfully wired the DHT22 sensor and implemented non-blocking `millis()` timing to read environmental data. However, a smart campus is only "smart" if that data can be centralized and analyzed. 

This lab builds the **Network Layer** of your project. You will connect your ESP32 to the internet and establish a data pipeline to the ThingSpeak cloud platform. This pipeline is the foundation for the AI and Machine Learning models you will build later in the semester, as it generates the continuous time-series dataset required for training.

---

## 3. Prerequisites & Materials

**Prerequisites:**
- Completed Topic 3 lab (DHT22 wiring, `isnan()` validation, and `millis()` timing).
- Wokwi account (free): [https://wokwi.com](https://wokwi.com)
- ThingSpeak account (free MathWorks account): [https://thingspeak.com](https://thingspeak.com)

**Materials (in Wokwi):**
- Your completed ESP32 + DHT22 circuit from Lab 3.
- Virtual Wi-Fi Network: `Wokwi-GUEST` (No password required).

*(Note: We will continue using the Wokwi environment established in previous labs. The DHT22 library is already installed in your project.)*

---

## 4. Activity 1: Connecting to Wi-Fi (20 points)

### Objective
Establish a connection between the ESP32 and the local Wi-Fi network.

### Instructions
Open your completed Wokwi project from Lab 3. You will now add the Wi-Fi connection logic to your existing code. 

Below is the **new** code required for Wi-Fi. You must integrate this into your existing DHT22 code.

```cpp
// --- NEW: Include the Wi-Fi library ---
#include <WiFi.h> 

// --- NEW: Network Credentials (Wokwi Virtual Network) ---
const char* ssid = "Wokwi-GUEST";
const char* password = ""; // Leave empty for Wokwi-GUEST

void setup() {
  // [STUDENT TASK: Keep your existing Serial.begin and dht.begin code here]
  
  // --- NEW: Initiate Wi-Fi Connection ---
  Serial.print("Connecting to Wi-Fi: ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);
  
  // Wait Loop (Blocking during setup is acceptable)
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  // Success & IP Address
  Serial.println("\nConnected successfully!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  // [STUDENT TASK: Keep your existing millis() sensor reading code here]
}
```

**Checkpoint:** Run the simulation. You should see the ESP32 connect to `Wokwi-GUEST`, print its assigned IP address, and then continue printing your DHT22 sensor readings.

---

## 5. Activity 2: Setting Up the Cloud Dashboard (20 points)

### Objective
Create a cloud database to store your time-series sensor data.

### Instructions
1. Go to [ThingSpeak](https://thingspeak.com) and log in.
2. Click **New Channel**.
3. Name the channel: `Smart Campus Node 1 - [Your Name]`.
4. Enable **Field 1** and name it `Temperature (C)`.
5. Enable **Field 2** and name it `Humidity (%)`.
6. Scroll down and click **Save Channel**.
7. Navigate to the **API Keys** tab. 
8. Copy your **Write API Key**. You will need this string of characters for the next activity.

---

## 6. Activity 3: The Data Pipeline (40 points)

### Objective
Combine your sensor reading logic with HTTP requests to send live data to your ThingSpeak channel.

### Instructions
You now have sensor data and a Wi-Fi connection. It is time to bridge them. 

Below is the **new** HTTP Client logic. You must insert this logic *inside* your existing `millis()` block, immediately after you have successfully read and validated the temperature and humidity.

```cpp
// --- NEW: Include HTTP Client Library (Add at the top of your file) ---
#include <HTTPClient.h> 

// --- NEW: ThingSpeak Details (Add below Wi-Fi credentials) ---
String serverName = "http://api.thingspeak.com/update";
String apiKey = "YOUR_WRITE_API_KEY"; // PASTE YOUR KEY HERE

void loop() {
  // [STUDENT TASK: Your existing millis() check goes here. 
  // IMPORTANT: Change your interval from 2000ms to 15000ms. 
  // ThingSpeak requires a minimum of 15 seconds between updates on free accounts.]
  
    // [STUDENT TASK: Your existing dht.readTemperature() and dht.readHumidity() code goes here]
    
    // [STUDENT TASK: Your existing isnan() validation check goes here]
    
    // --- NEW: Send Data to Cloud ---
    // Only attempt to send if Wi-Fi is connected
    if(WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      
      // Construct the API URL with your key and sensor values
      // Note: We convert the float variables to Strings to append them to the URL
      String serverPath = serverName + "?api_key=" + apiKey + 
                          "&field1=" + String(temperature) + 
                          "&field2=" + String(humidity);
      
      // Initialize connection and send GET request
      http.begin(serverPath.c_str());
      int httpResponseCode = http.GET();
      
      if (httpResponseCode > 0) {
        Serial.print("Data sent to ThingSpeak. HTTP Response code: ");
        Serial.println(httpResponseCode); // 200 means success
      } else {
        Serial.print("Error sending data. Code: ");
        Serial.println(httpResponseCode);
      }
      
      // Free resources
      http.end();
    } else {
      Serial.println("Wi-Fi Disconnected. Cannot send data.");
    }
    
    // [STUDENT TASK: Update your lastReadTime variable here]
  // } // End of millis() if-statement
}
```

**Checkpoint:** Run the simulation. Change the temperature and humidity sliders on the DHT22 in Wokwi. Check your ThingSpeak dashboard; you should see the charts updating every 15 seconds!

---

## 7. Activity 4: The Reliability Challenge (20 points)

### Objective
Implement non-blocking network reconnection logic.

### Background
**The Reality of IoT:** Wi-Fi networks drop. If your ESP32 loses connection and you use a blocking `while` loop to reconnect inside the `loop()`, your entire system freezes. Sensors stop reading, and local control is lost.

### The Challenge
Modify your code to automatically reconnect to Wi-Fi if the connection drops, **without** using `delay()` or a blocking `while` loop. You must apply the same `millis()` logic you learned in Lab 3, but this time apply it to the network status.

**Requirements:**
1. Create a new timing variable (e.g., `unsigned long lastWifiCheck = 0;`).
2. In your `loop()`, write a new `if` statement that checks the `WiFi.status()` every 10 seconds (10000 ms).
3. If the status is NOT `WL_CONNECTED`, call `WiFi.reconnect();` and print `"Attempting to reconnect..."` to the Serial Monitor.
4. **Crucial:** This new Wi-Fi check must run independently of your 15-second sensor reading cycle. Do not nest them inside each other.

---

## 8. Submission Requirements

Submit the following items through the Moodle assignment portal:

1. **Wokwi Project Link:** URL to your completed, public Wokwi project (including the Activity 4 reconnection logic).
2. **ThingSpeak Link:** The public URL to your ThingSpeak channel showing the collected data charts. *(Make sure your channel is set to Public in the Sharing tab).*
3. **Arduino Code:** Your final `.ino` file.
4. **Lab Report (PDF):**
   - Include a screenshot of your ThingSpeak dashboard showing data points.
   - **Reflection:** Explain why non-blocking network code is critical when collecting datasets for machine learning models. What happens to your dataset if the device freezes during a network outage?

**Due Date:** End of the lab session.

---
*Prepared by Dr. Akram Fatayer | Al-Zaytoonah University of Jordan*
