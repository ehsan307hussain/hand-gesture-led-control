import cv2
import mediapipe as mp
import time
import serial

TOTAL_LEDS = 36
START_LED = 4
END_LED = 15
ACTIVE_LEDS = END_LED - START_LED + 1

X_MIN = 0.2
X_MAX = 0.8

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

previous_x = None
previous_time = None

led_count = 0
speed = 0

esp32 = serial.Serial("/dev/ttyUSB0", 115200)
time.sleep(2)

last_sent = -1

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    h, w, _ = frame.shape

    if results.multi_hand_landmarks:

        hand = results.multi_hand_landmarks[0]
        index = hand.landmark[8]

        x = index.x
        y = index.y

        px = int(x * w)
        py = int(y * h)

        # Draw index fingertip
        cv2.circle(frame, (px, py), 6,
                   (0, 255, 0), -1)

        # Map finger position to active LEDs
        position = (x - X_MIN) / (X_MAX - X_MIN)
        position = max(0, min(1, position))

        led_count = round(position * ACTIVE_LEDS)
                # Send LED count to ESP32
        if led_count != last_sent:
            esp32.write(f"{led_count}\n".encode())
            last_sent = led_count

        # Calculate finger speed
        current_time = time.monotonic()

        if previous_x is not None:

            dt = current_time - previous_time

            if dt > 0:
                speed = abs(x - previous_x) / dt

        previous_x = x
        previous_time = current_time

    else:
        previous_x = None
        previous_time = None
        speed = 0

    # Draw movement boundaries
    left = int(X_MIN * w)
    right = int(X_MAX * w)

    cv2.line(frame, (left, 80),
             (left, h - 80), (150, 150, 150), 1)

    cv2.line(frame, (right, 80),
             (right, h - 80), (150, 150, 150), 1)

    # Draw only the active LED section
    spacing = (w - 80) / ACTIVE_LEDS
    led_y = h - 50
    radius = 10

    for i in range(ACTIVE_LEDS):

        led_x = int(40 + (i + 0.5) * spacing)

        if i < led_count:
            color = (0, 255, 0)
        else:
            color = (80, 80, 80)

        cv2.circle(
            frame,
            (led_x, led_y),
            radius,
            color,
            -1
        )

    # Display information
    cv2.putText(
        frame,
        f"LEDs: {led_count}/{ACTIVE_LEDS}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8, (0, 255, 0), 2
    )

    cv2.putText(
        frame,
        f"Speed: {speed:.2f}",
        (20, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (255, 255, 255), 2
    )

    cv2.imshow("Finger Controlled LED Strip", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
esp32.write(b"0\n")
esp32.close()

cap.release()
hands.close()
cv2.destroyAllWindows()
