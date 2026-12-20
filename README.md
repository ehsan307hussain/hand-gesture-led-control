# Hand Gesture LED Control

A two-part project exploring the integration of Computer Vision, Python, and Embedded Systems to control virtual and physical LEDs using hand gestures.

## Part 1 — Virtual LED Control

Control virtual LEDs on the screen by changing the distance between the thumb and index finger.

### Technologies

- Python
- OpenCV
- MediaPipe Hands
- Hand landmark tracking
- Euclidean distance
- Position mapping

## Part 2 — Finger-Controlled Physical LED Strip

An extension of Part 1 that brings virtual LED control into the physical world using an ESP32 and a WS2812B addressable LED strip.

The horizontal position of the index fingertip is mapped to the number of LEDs to illuminate. Python sends this value to the ESP32 through serial communication, allowing the physical LED strip to respond to finger movements in real time.

### Technologies

- Python
- OpenCV
- MediaPipe
- PySerial
- ESP32
- ESP-IDF
- UART communication
- RMT peripheral
- WS2812B LED strip

### System Architecture

```text
Camera
  |
MediaPipe Hand Tracking
  |
Index Fingertip (Landmark 8)
  |
Horizontal Position Mapping
  |
Python / PySerial
  |
USB-to-UART Communication
  |
ESP32
  |
RMT Peripheral
  |
WS2812B LED Strip
```

### Hardware Requirements

- ESP32 development board
- WS2812B LED strip
- 5V external power supply
- USB cable
- Webcam
- Jumper wires

### Hardware Connections

| LED Strip | Connection |
|---|---|
| DIN | ESP32 GPIO18 |
| 5V | External 5V power supply |
| GND | Common ground with ESP32 and power supply |

A suitable 3.3V-to-5V logic level shifter is recommended for reliable data transmission.

### Installation

Clone the repository:

```bash
git clone https://github.com/ehsan307hussain/hand-gesture-led-control.git

cd hand-gesture-led-control
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run Part 1

```bash
python part1_virtual_led_control/finger_distance.py
```

### Run Part 2

Build and flash the ESP32 firmware using ESP-IDF:

```bash
cd part2_finger_led_strip_control/esp32_firmware

idf.py build
idf.py -p /dev/ttyUSB0 flash
```

Return to the repository root:

```bash
cd ../..
```

Test serial communication:

```bash
python part2_finger_led_strip_control/serial_test.py
```

Close the serial test before running the main application:

```bash
python part2_finger_led_strip_control/finger_position.py
```

Adjust the serial port in the Python scripts if necessary.

### Serial Communication Configuration

| Parameter | Value |
|---|---|
| Protocol | UART |
| Baud rate | 115200 |
| Data bits | 8 |
| Parity | None |
| Stop bits | 1 |
| Message format | Integer followed by newline |

### Educational Objectives

- Understanding hand landmark tracking.
- Mapping computer vision data to hardware control values.
- Using PySerial to communicate with microcontrollers.
- Understanding UART communication between Python and ESP32.
- Controlling addressable LEDs using the ESP32 RMT peripheral.
- Integrating software and hardware for real-time applications.

## Author

Ehsan Hussain
