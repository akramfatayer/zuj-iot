# Topic 5 Lab Assignment: The Messenger (MQTT)
**Course:** Internet of Things (IoT) — Smart Campus Monitoring System
**Instructor:** Dr. Akram Fatayer, Al-Zaytoonah University of Jordan
**Project Block:** Block 4

---

## 🎯 Lab Objectives
By the end of this 90-minute session, you will be able to:
1. Integrate the `PubSubClient` library to establish a persistent TCP connection to an MQTT broker.
2. Publish real-time DHT22 sensor data to specific MQTT topics.
3. Implement a callback function to subscribe to a command topic.
4. Remotely control a physical LED on your ESP32 using the HiveMQ Web Client.

---

## 🛠️ Prerequisites & Harmonic Flow
This lab builds directly on your work from **Topic 4 (The Network)**. 
*   **Hardware:** You will use the exact same ESP32 + DHT22 circuit from last week.
*   **New Component:** Add one LED (with a 220Ω or 330Ω resistor) connected to **GPIO 2** (D2) and GND.
*   **Software:** You will need the `PubSubClient` library by Nick O'Leary installed in your Arduino IDE.

---

## 📝 Activity 1: Connecting to the HiveMQ Broker (20 Points)

HTTP required us to open and close a connection for every single message. MQTT uses a **persistent connection**. In this activity, we will connect to the public HiveMQ broker.

### The Scaffold Code
We are introducing the `PubSubClient` object. Notice how it wraps around the standard `WiFiClient` you used last week.

```cpp
#include <WiFi.h>
#include <PubSubClient.h>

// [STUDENT TASK: Insert your Wi-Fi credentials from Lab 4 here]
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT Broker Settings
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;

WiFiClient espClient;
PubSubClient client(espClient);

void setup_wifi() {
  // [STUDENT TASK: Paste your Wi-Fi connection loop from Lab 4 here]
}

void reconnect() {
  // Loop until we're reconnected
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    
    // Create a random client ID to avoid collisions on the public broker
    String clientId = "ESP32Client-";
    clientId += String(random(0xffff), HEX);
    
    // Attempt to connect
    if (client.connect(clientId.c_str())) {
      Serial.println("connected to HiveMQ!");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" try again in 5 seconds");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  setup_wifi();
  
  // Configure the MQTT client
  client.setServer(mqtt_server, mqtt_port);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  // This is critical: it keeps the connection alive and processes incoming messages
  client.loop(); 
}
```

**Deliverable 1:** Flash this code. Show your instructor the Serial Monitor successfully printing `"connected to HiveMQ!"`.

---

## 📝 Activity 2: Publishing Sensor Data (30 Points)

Now that we are connected, let's send our DHT22 data. Unlike ThingSpeak's 15-second limit, MQTT can handle data as fast as you can send it. However, we will stick to a 5-second interval using our `millis()` pattern.

### The Scaffold Code
Integrate your DHT22 reading logic and use `client.publish()`.

```cpp
// [STUDENT TASK: Include DHT.h and define your DHTPIN and DHTTYPE from Lab 3]

// [STUDENT TASK: Define your millis() timing variables here. Set interval to 5000ms]

// Define your unique topics. Replace 'YOUR_ID' with your student ID to avoid collisions!
const char* topic_temp = "zuj/campus/YOUR_ID/temperature";
const char* topic_hum = "zuj/campus/YOUR_ID/humidity";

void setup() {
  // ... previous setup code ...
  // [STUDENT TASK: Initialize the DHT sensor]
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  // [STUDENT TASK: Implement your millis() non-blocking timer here]
  // if (currentMillis - previousMillis >= interval) { ...
  
      // [STUDENT TASK: Read temperature and humidity. Check for isnan() errors]
      
      // Convert floats to Strings, then to character arrays for MQTT
      String tempStr = String(t, 1); // 1 decimal place
      String humStr = String(h, 1);
      
      // Publish the data
      client.publish(topic_temp, tempStr.c_str());
      client.publish(topic_hum, humStr.c_str());
      
      Serial.println("Published: " + tempStr + "°C and " + humStr + "%");
      
  // } // End of millis() timer
}
```

**Deliverable 2:** Open the [HiveMQ Web Client](http://www.hivemq.com/demos/websocket-client/). Connect to the broker, and **Subscribe** to your specific topic (e.g., `zuj/campus/YOUR_ID/#`). Take a screenshot showing your sensor data arriving in the browser.

---

## 📝 Activity 3: Subscribing to Commands (50 Points)

This is where MQTT shines. We will now listen for incoming messages to control a physical LED. This requires a **Callback Function** — a function that runs automatically whenever a message arrives.

### The Scaffold Code
Add the LED definition, the callback function, and update your `reconnect()` function to subscribe to the command topic.

```cpp
#define LED_PIN 2 // The pin your LED is connected to

const char* topic_cmd = "zuj/campus/YOUR_ID/led";

// The Callback Function: This runs automatically when a message arrives
void callback(char* topic, byte* payload, unsigned int length) {
  Serial.print("Message arrived on topic: ");
  Serial.println(topic);
  
  // Convert the payload byte array into a String
  String message = "";
  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  Serial.print("Payload: ");
  Serial.println(message);

  // Execute the command
  if (message == "ON") {
    digitalWrite(LED_PIN, HIGH);
    Serial.println("Action: LED turned ON");
  } 
  else if (message == "OFF") {
    digitalWrite(LED_PIN, LOW);
    Serial.println("Action: LED turned OFF");
  }
}

void setup() {
  // ... previous setup code ...
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW); // Ensure it starts off
  
  // Tell the client which function to call when a message arrives
  client.setCallback(callback);
}

void reconnect() {
  while (!client.connected()) {
    // ... previous connection code ...
    
    if (client.connect(clientId.c_str())) {
      Serial.println("connected to HiveMQ!");
      
      // CRITICAL: We must subscribe AFTER we successfully connect
      client.subscribe(topic_cmd);
      Serial.println("Subscribed to command topic.");
      
    } else {
      // ... previous failure code ...
    }
  }
}
```

**Deliverable 3:** 
1. Flash the complete code.
2. Go to the HiveMQ Web Client.
3. In the **Publish** section, enter your command topic (`zuj/campus/YOUR_ID/led`).
4. Type `ON` in the message box and click Publish. Your physical LED should turn on instantly.
5. Type `OFF` and click Publish. The LED should turn off.
6. Demonstrate this bidirectional control to your instructor.

---

## 📤 Final Submission
Compile your code, screenshots of the HiveMQ Web Client receiving your data, and a brief explanation of why `client.loop()` is necessary into a single PDF Lab Report. Submit it to the Moodle portal under **Block 4: The Messenger**.
