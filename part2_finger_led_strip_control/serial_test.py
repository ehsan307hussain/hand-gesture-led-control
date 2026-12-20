import serial
import time

esp32 = serial.Serial("/dev/ttyUSB0", 115200)

time.sleep(2)

try:
    while True:

        count = input("Enter LED count (0-12): ")

        esp32.write(f"{count}\n".encode())

        print(f"Sent: {count}")

except KeyboardInterrupt:
    pass

finally:
    esp32.write(b"0\n")
    esp32.close()
