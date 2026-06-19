# ESP32 Hardware Troubleshooting Cheat Sheet

**Course:** Internet of Things (0135448)  
**Instructor:** Dr. Akram Fatayer, ZUJ  

When moving from simulation to physical hardware, things will break. This is normal. Use this cheat sheet to diagnose and fix the 5 most common physical layer issues in the lab.

---

## 1. "Port Not Found" or "No COM Port"

**The Problem:** You plugged in the ESP32, but the Arduino IDE `Tools > Port` menu is grayed out or doesn't show a new COM port.

**The Fixes:**
*   **The Cable:** 90% of the time, you are using a "charge-only" USB cable that came with a cheap device. You **must** use a data-sync cable. Try swapping cables with a neighbor.
*   **The Driver:** Did you install the correct driver for your specific board's USB-to-Serial chip (CP2102 or CH340)? See the *Hardware Setup Guide*.
*   **The Port:** On Windows, open Device Manager and look under "Ports (COM & LPT)". If you see a yellow triangle, right-click and update the driver.

---

## 2. "Fatal Error: Failed to connect to ESP32"

**The Problem:** You clicked Upload, the IDE says `Connecting...`, but it eventually times out with a fatal error.

**The Fixes:**
*   **The BOOT Button:** The classic ESP32 WROOM-32 sometimes fails to enter flash mode automatically. When you see `Connecting...`, press and hold the physical "BOOT" button on the board until the upload percentage starts.
*   **The EN Pin:** Ensure nothing is wired to the `EN` (Enable) pin on the ESP32. Pulling this pin low prevents the board from booting.
*   **The Cable (Again):** A weak USB cable might provide enough power to turn on the red LED, but not enough data bandwidth to flash the chip.

---

## 3. "Garbage Text in the Serial Monitor"

**The Problem:** The code uploaded successfully, but the Serial Monitor is printing weird symbols like `⸮⸮⸮⸮x⸮`.

**The Fixes:**
*   **Baud Rate Mismatch:** Look at the bottom right corner of the Serial Monitor window. It probably says `9600 baud`. Change it to match your code: `115200 baud`.
*   **Reset the Board:** Press the physical "EN" or "RST" button on the ESP32 once to restart the program from the beginning.

---

## 4. "Sensor Read Failure! (NaN)"

**The Problem:** The ESP32 is running, but your `isnan()` check is triggering, and the Serial Monitor says "ERROR: Sensor read failure!".

**The Fixes:**
*   **The Power Rail:** Did you connect the DHT22 VCC to `5V` instead of `3V3`? The ESP32 is a 3.3V logic device. Move the red wire to the `3V3` pin.
*   **The Data Pin:** Did you connect the DHT22 DATA pin to the correct GPIO? Check your code (`#define DHTPIN 4`) and ensure the wire is actually in GPIO 4.
*   **The Pull-up Resistor:** If you are using a bare 4-pin DHT22 (not mounted on a small PCB module), you *must* add a 10kΩ resistor between the VCC and DATA pins. Wokwi simulates this automatically; reality does not.
*   **The Breadboard:** Breadboards have split power rails down the middle. Ensure your wires are actually in the same continuous row.

---

## 5. "Wi-Fi Disconnected. Cannot send data."

**The Problem:** The sensor is reading fine, but the HTTP request fails or the Wi-Fi won't connect.

**The Fixes:**
*   **Credentials:** Did you remember to change `Wokwi-GUEST` to the physical classroom Wi-Fi name and password? Check for typos and case sensitivity.
*   **2.4GHz Only:** The ESP32 **only** supports 2.4GHz Wi-Fi networks. It cannot see or connect to 5GHz networks. If you are using a mobile hotspot, ensure "Maximize Compatibility" or "2.4GHz" is enabled.
*   **Captive Portals:** The ESP32 cannot connect to university Wi-Fi networks that require a web-page login (Captive Portals) using standard code. Use the dedicated IoT lab network provided by the instructor.
