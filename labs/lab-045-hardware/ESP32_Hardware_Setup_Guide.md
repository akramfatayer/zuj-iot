# ESP32 Hardware Setup Guide: From Simulation to Reality

**Course:** Internet of Things (0135448)  
**Instructor:** Dr. Akram Fatayer, ZUJ  

Welcome to the physical hardware phase of the course! While Wokwi is an excellent simulator, real-world IoT engineering requires dealing with physical drivers, COM ports, and board variants. This guide will help you identify your specific ESP32 board and configure your computer to program it.

---

## Step 1: Identify Your ESP32 Variant

The "ESP32" is actually a family of chips, and manufacturers mount them on many different development boards. The two most common boards you will encounter in our lab are the **ESP32 DevKit V1 (WROOM-32)** and the newer **ESP32-S3 DevKitC**.

Look closely at the large metallic square (the RF shield) on your board:

1.  **ESP-WROOM-32 (The Classic):** If the shield says "WROOM-32", you have the classic ESP32. It uses a Micro-USB cable.
2.  **ESP32-S3 (The Modern):** If the shield says "ESP32-S3", you have the newer variant. It usually has two USB-C ports (labeled "UART" and "USB").

---

## Step 2: Identify Your USB-to-Serial Chip

To program the ESP32, your computer needs to talk to it via USB. Because the classic ESP32 chip doesn't speak USB natively, boards include a "bridge" chip. You must install the correct driver for this specific chip.

Look at the small black chip near the USB port on your board (you may need a magnifying glass or your phone camera):

*   **Square chip (CP2102):** This is the Silicon Labs CP2102. It is very common and highly reliable.
*   **Rectangular chip (CH340 or CH9102):** This is the WCH CH340 family. It is often found on budget-friendly boards.
*   **No bridge chip (ESP32-S3 Native USB):** If you have an ESP32-S3 and plug into the port labeled "USB", the S3 chip handles USB natively—no bridge chip required!

---

## Step 3: Install the Drivers (Windows/Mac)

If you plug in your board and the Arduino IDE does not show a new "COM" port (Windows) or "/dev/cu.usbserial" port (Mac), you need to install the driver you identified in Step 2.

*   **For CP2102 Boards:** Download the "CP210x USB to UART Bridge VCP Drivers" from the official Silicon Labs website. Extract the ZIP and run the installer.
*   **For CH340/CH9102 Boards:** Download the "CH341SER" driver from the WCH website. Extract and run the installer.
*   **For ESP32-S3 (Native USB):** Modern Windows 10/11 and macOS usually recognize the native CDC USB automatically. No driver download is needed.

*Note: You must restart the Arduino IDE after installing a driver.*

---

## Step 4: Configure the Arduino IDE

Now that your computer can see the board, you must tell the Arduino IDE how to compile code for it.

1.  Open the Arduino IDE.
2.  Go to **Tools > Board > esp32**.
3.  Select the correct board profile based on your hardware:
    *   For classic WROOM-32 boards: Select **"DOIT ESP32 DEVKIT V1"** or **"ESP32 Dev Module"**.
    *   For S3 boards: Select **"ESP32S3 Dev Module"**.
4.  Go to **Tools > Port** and select the COM port that appeared when you plugged in the board.

---

## Step 5: The "Boot Button" Trick

When you click "Upload" in the Arduino IDE, you will see the message `Connecting...` at the bottom of the screen. 

Some classic ESP32 boards have a hardware quirk where they fail to enter "flash mode" automatically. If the IDE gets stuck on `Connecting...` and eventually times out with a "Fatal Error":

1.  Click Upload again.
2.  When you see `Connecting...`, **press and hold the "BOOT" button** on your ESP32 board.
3.  Once you see the upload progress percentages (`Writing at 0x00010000... (10 %)`), release the button.

*(Note: ESP32-S3 boards and high-quality classic boards usually handle this automatically and do not require the button press).*
