# Lab 4.5: From Simulation to Reality

**Course:** Internet of Things (0135448)  
**Instructor:** Dr. Akram Fatayer (a.fatayer@zuj.edu.jo)  
**Topic:** 4.5 (Hardware Bridge)  
**Lab Duration:** 90 minutes  
**Points:** 100 points  

---

## 1. Learning Objectives

By the end of this lab, you will be able to:
- Identify your specific ESP32 hardware variant and install the correct USB-to-Serial drivers.
- Wire a physical DHT22 sensor to an ESP32 microcontroller using a breadboard.
- Flash your existing Wokwi simulation code onto physical hardware.
- Troubleshoot common physical layer issues (COM ports, power rails, floating pins).

---

## 2. Project Context: The Physical Layer

For the past three weeks, you have built the Smart Campus Monitoring System entirely in the Wokwi simulator. You have successfully written code to read sensors, validate data, connect to Wi-Fi, and transmit time-series data to the ThingSpeak cloud.

Today, you cross the bridge from software to hardware. You will take the exact code you wrote in Lab 4 and run it on a physical ESP32. This is a critical milestone: real-world AI models rely on physical sensors, and physical sensors introduce real-world noise, power fluctuations, and wiring challenges that simulators hide.

---

## 3. Prerequisites & Materials

**Prerequisites:**
- Completed Lab 4 (Wokwi project with Wi-Fi and ThingSpeak integration).
- Arduino IDE installed on your laptop.
- Read the *ESP32 Hardware Setup Guide* provided by the instructor.

**Materials (per student/pair):**
- 1x ESP32 Development Board (Classic WROOM-32 or S3 variant)
- 1x DHT22 Temperature and Humidity Sensor
- 1x Breadboard
- 3x Jumper Wires (Male-to-Female or Male-to-Male depending on your sensor module)
- 1x Micro-USB or USB-C Data Cable (Ensure it is a *data* cable, not just a charging cable!)

---

## 4. Activity 1: Board Identification & Driver Setup (20 points)

Before wiring anything, you must ensure your computer can communicate with the ESP32.

### Instructions
1. Examine your ESP32 board. Identify if it is a classic WROOM-32 or an S3 variant.
2. Identify the USB-to-Serial chip (CP2102, CH340, or Native USB).
3. Plug the ESP32 into your laptop using the USB cable.
4. Open the Arduino IDE. Check **Tools > Port**.
   - If a new COM port (Windows) or `/dev/cu.usbserial` (Mac) appears, you are ready.
   - If no port appears, download and install the correct driver for your chip (refer to the *Hardware Setup Guide*).
5. Select the correct board under **Tools > Board > esp32** (e.g., "DOIT ESP32 DEVKIT V1" or "ESP32S3 Dev Module").

**Checkpoint:** Take a screenshot of your Arduino IDE showing the correct Board and Port selected.

---

## 5. Activity 2: Physical Wiring (30 points)

You will now replicate your Wokwi circuit on the physical breadboard.

### Instructions
1. **Disconnect the ESP32 from USB power.** Never wire a live circuit.
2. Place the ESP32 onto the breadboard, straddling the center trench.
3. Connect the DHT22 sensor according to the table below. 

*Crucial Variant Note: Pin layouts differ between ESP32 variants. Always read the silkscreen labels printed directly on your specific board.*

| DHT22 Pin | ESP32 Pin (Classic) | ESP32-S3 Pin | Wire Color (suggested) |
|-----------|---------------------|--------------|------------------------|
| VCC (+) | 3V3 | 3V3 | Red |
| DATA (out) | GPIO 4 (D4) | GPIO 4 | Yellow or Green |
| GND (-) | GND | GND | Black |

*(Note: If you are using a bare DHT22 component with 4 pins, you must add a 10kΩ pull-up resistor between VCC and DATA. If you are using a DHT22 module mounted on a small PCB with 3 pins, the resistor is already built-in).*

**Checkpoint:** Have the instructor or TA verify your wiring before plugging the USB cable back in.

---

## 6. Activity 3: Flashing the Code (30 points)

It is time to bring your code into the real world.

### Instructions
1. Open your completed Wokwi project from Lab 4.
2. Copy all the code and paste it into a new sketch in the Arduino IDE.
3. **Update Credentials:** Change the Wi-Fi credentials in your code from `Wokwi-GUEST` to the physical classroom network provided by the instructor.
   ```cpp
   const char* ssid = "Classroom_IoT_Net";
   const char* password = "Provided_Password"; 
   ```
4. Click the **Upload** arrow in the Arduino IDE.
5. Watch the console at the bottom. If it gets stuck on `Connecting...`, press and hold the **BOOT** button on your ESP32 until the upload begins.
6. Once the upload says "Done uploading", open the **Serial Monitor** (magnifying glass icon in the top right).
7. Set the baud rate in the bottom right corner of the Serial Monitor to **115200**.

**Checkpoint:** You should see the ESP32 connect to the classroom Wi-Fi and begin printing real temperature and humidity readings!

---

## 7. Activity 4: The Real-World Data Test (20 points)

Simulated data is perfect. Real data is messy. Let's test your physical pipeline.

### Instructions
1. Open your ThingSpeak dashboard in a web browser.
2. Verify that new data points are arriving every 15 seconds.
3. **The Breath Test:** Gently breathe warm air onto the physical DHT22 sensor for 5 seconds.
4. Watch the Serial Monitor to see the humidity and temperature spike.
5. Wait 15 seconds and verify that the spike appears on your ThingSpeak cloud charts.

---

## 8. Submission Requirements

Submit the following items through the Moodle assignment portal:

1. **IDE Screenshot:** Showing the correct Board and Port selected (Activity 1).
2. **Hardware Photo:** A clear, well-lit photo of your physical breadboard wiring (Activity 2).
3. **ThingSpeak Screenshot:** A screenshot of your ThingSpeak dashboard showing the "Breath Test" spike in the data (Activity 4).
4. **Lab Report (PDF):**
   - Include your photos and screenshots.
   - **Reflection:** What was the most challenging part of moving from simulation to physical hardware today? Did you encounter any driver, COM port, or wiring issues that Wokwi hid from you?

**Due Date:** End of the lab session.

---
*Prepared by Dr. Akram Fatayer | Al-Zaytoonah University of Jordan*
