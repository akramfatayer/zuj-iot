# Topic 6 Lab Assignment: The Dashboard (Block 5)

**Course:** Internet of Things (IoT)
**Instructor:** Dr. Akram Fatayer, Al-Zaytoonah University of Jordan
**Project Block:** Block 5 — The Dashboard
**Total Points:** 100

---

## 🎯 Lab Objectives
By the end of this 90-minute session, you will be able to:
1. Configure a cloud-based IoT dashboard using ThingSpeak.
2. Integrate HTTP GET requests into an existing MQTT codebase without blocking the execution loop.
3. Apply the `millis()` timing pattern to respect cloud API rate limits.
4. Design visual widgets (Gauges and Charts) to monitor the Smart Campus node in real-time.

---

## 🛠️ Prerequisites & Harmonic Flow
This lab builds directly on **Lab 5 (The Messenger)**. You will not start from scratch.
*   **Hardware:** You will use the exact same Wokwi simulation circuit (ESP32 + DHT22 + LED) from Lab 5.
*   **Software:** You will start with your completed, working MQTT code from Lab 5.

---

## 📝 Activity 1: Setting Up the ThingSpeak Channel (20 Points)

Before we write any code, we need a secure database in the cloud to receive our data.

### Step-by-Step:
1. Go to [ThingSpeak.com](https://thingspeak.com/) and log in (or create a free MathWorks account).
2. Click **New Channel**.
3. Configure the channel exactly as follows:
   *   **Name:** Smart Campus Node - [Your Name]
   *   **Field 1:** Temperature (°C)
   *   **Field 2:** Humidity (%)
   *   **Field 3:** LED Status (0/1)
4. Scroll down and click **Save Channel**.
5. Navigate to the **API Keys** tab.
6. **[STUDENT TASK]** Copy your **Write API Key** and save it in a text file. You will need it for Activity 2.

**Deliverable 1:** Show your TA the newly created channel with the three fields enabled.

---

## 💻 Activity 2: The Dual-Protocol Integration (50 Points)

In professional IoT, we use **MQTT** for instant control (sub-second latency) and **HTTP** for historical data logging. In this activity, you will add ThingSpeak HTTP logging to your existing MQTT code.

ThingSpeak's free tier has a strict **15-second rate limit**. If you send data faster, it will be dropped. You must use the `millis()` pattern to ensure the HTTP request only fires every 15 seconds, while allowing the MQTT `client.loop()` to run continuously.

### The Scaffolded Code

Below is the new code required for ThingSpeak. **Your task is to integrate this into your existing Lab 5 code.**

```cpp
// --- NEW LIBRARIES (Add to the top) ---
#include <HTTPClient.h>

// --- NEW CREDENTIALS (Add below your MQTT credentials) ---
String thingSpeakApiKey = "YOUR_WRITE_API_KEY_HERE"; // [STUDENT TASK: Paste your key]

// --- NEW TIMING VARIABLES (Add below your existing variables) ---
unsigned long lastThingSpeakUpdate = 0;
const long thingSpeakInterval = 15000; // 15 seconds (DO NOT lower this)

void setup() {
  // [STUDENT TASK: Keep your existing setup() code here]
  // (Serial.begin, dht.begin, WiFi setup, MQTT setup)
}

void loop() {
  // [STUDENT TASK: Keep your existing MQTT client.loop() and reconnect logic here]
  
  unsigned long currentMillis = millis();
  
  // --- NEW: ThingSpeak HTTP Update Loop ---
  if (currentMillis - lastThingSpeakUpdate >= thingSpeakInterval) {
    lastThingSpeakUpdate = currentMillis;
    
    // [STUDENT TASK: Read the DHT22 sensor here. Store in 'temp' and 'hum' variables]
    // [STUDENT TASK: Add your isnan() validation check here]
    
    // Construct the ThingSpeak URL
    String url = "http://api.thingspeak.com/update?api_key=" + thingSpeakApiKey + 
                 "&field1=" + String(temp) + 
                 "&field2=" + String(hum) + 
                 "&field3=" + String(ledState); // Assuming ledState is 0 or 1
                 
    // Send the HTTP GET request
    HTTPClient http;
    http.begin(url);
    int httpCode = http.GET();
    
    if (httpCode > 0) {
      Serial.print("ThingSpeak Update Successful. HTTP Code: ");
      Serial.println(httpCode);
    } else {
      Serial.println("Error sending to ThingSpeak");
    }
    http.end(); // Free resources
    
    // [STUDENT TASK: Keep your existing MQTT publish code here, so data goes to BOTH platforms]
  }
}

// [STUDENT TASK: Keep your existing callback() function for the LED here]
```

**Deliverable 2:** Run the simulation. Show your TA the Serial Monitor confirming successful HTTP updates (Code 200) every 15 seconds, while demonstrating that the LED still responds instantly to MQTT commands via HiveMQ.

---

## 📊 Activity 3: Building the Visual Dashboard (30 Points)

Now that data is flowing into ThingSpeak, let's make it actionable.

### Step-by-Step:
1. Go to your ThingSpeak Channel's **Private View**.
2. You should see default line charts for Fields 1, 2, and 3 populating with data.
3. Click **Add Widgets** -> **Gauge** -> **Next**.
4. Configure the Temperature Gauge:
   *   **Name:** Server Room Temp
   *   **Field:** Field 1 (Temperature)
   *   **Min / Max:** 10 / 50
   *   **Ranges:** 
       *   10 to 25 (Green / Safe)
       *   25 to 35 (Yellow / Warning)
       *   35 to 50 (Red / Critical)
5. Click **Create**.
6. **[STUDENT TASK]** Create a second Gauge for Humidity (Field 2) with appropriate ranges (e.g., 30-60% is Green).
7. Go to the **Sharing** tab and select "Share channel view with everyone".

**Deliverable 3:** Provide the public URL of your ThingSpeak dashboard to your TA. The dashboard must show live data updating on the charts and the two configured gauges.

---

## 🏁 Final Submission
Submit a single PDF to the Moodle portal containing:
1. Your complete, integrated `.ino` code.
2. A screenshot of your Serial Monitor showing successful ThingSpeak updates.
3. The public URL to your ThingSpeak dashboard.

*End of Lab 6*
