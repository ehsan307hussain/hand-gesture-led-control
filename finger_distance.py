
import cv2
import mediapipe as mp
import math

# =====================================
# 1. Configuration
# =====================================

MIN_DISTANCE = 0.20
MAX_DISTANCE = 1.90

TOTAL_LEDS = 36
ACTIVE_LEDS = 10

CENTER = TOTAL_LEDS // 2
MAX_PAIRS = ACTIVE_LEDS // 2

# =====================================
# 2. Initialize MediaPipe
# =====================================

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

# =====================================
# 3. Main loop
# =====================================

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    rgb_frame = cv2.cvtColor(
        frame, cv2.COLOR_BGR2RGB
    )

    results = hands.process(rgb_frame)

    # Default: LEDs OFF
    pairs = 0
    led_count = 0

    if results.multi_hand_landmarks:

        for hand in results.multi_hand_landmarks:

            # =====================================
            # 4. Extract landmarks
            # =====================================

            thumb = hand.landmark[4]
            index = hand.landmark[8]

            wrist = hand.landmark[0]
            middle_base = hand.landmark[9]

            # Convert to pixel coordinates
            x1 = int(thumb.x * w)
            y1 = int(thumb.y * h)

            x2 = int(index.x * w)
            y2 = int(index.y * h)

            x3 = int(wrist.x * w)
            y3 = int(wrist.y * h)

            x4 = int(middle_base.x * w)
            y4 = int(middle_base.y * h)

            # =====================================
            # 5. Distance measurement
            # =====================================

            distance = math.hypot(
                x2 - x1, y2 - y1
            )

            reference_distance = math.hypot(
                x4 - x3, y4 - y3
            )

            # =====================================
            # 6. Distance normalization
            # =====================================

            if reference_distance > 0:
                normalized_distance = (
                    distance / reference_distance
                )
            else:
                normalized_distance = 0

            # =====================================
            # 7. Mapping and clamping
            # =====================================

            ratio = (
                (normalized_distance - MIN_DISTANCE)
                / (MAX_DISTANCE - MIN_DISTANCE)
            )

            ratio = max(0.0, min(1.0, ratio))

            pairs = round(ratio * MAX_PAIRS)

            led_count = pairs * 2

            # =====================================
            # 8. Draw finger distance
            # =====================================

            cv2.line(
                frame, (x1, y1), (x2, y2),
                (0, 255, 255), 3
            )

            cv2.circle(
                frame, (x1, y1), 7,
                (0, 255, 255), -1
            )

            cv2.circle(
                frame, (x2, y2), 7,
                (0, 255, 255), -1
            )


            # =====================================
            # 9. Draw reference distance
            # =====================================

         
            # =====================================
            # 10. Display measurements
            # =====================================

            cv2.putText(
                frame,
                f"Finger Distance: {distance:.1f} px",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 255), 2
            )

            cv2.putText(
                frame,
                f"Reference: {reference_distance:.1f} px",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 0), 2
            )

            cv2.putText(
                frame,
                f"Normalized: {normalized_distance:.3f}",
                (20, 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255, 255, 255), 2
            )

    # =====================================
    # 11. Calculate symmetric boundaries
    # =====================================

    left_led = CENTER - pairs
    right_led = CENTER + pairs - 1

    # =====================================
    # 12. Display LED count
    # =====================================

    cv2.putText(
        frame,
        f"LEDs: {led_count}/{ACTIVE_LEDS}",
        (20, 130),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8, (0, 255, 0), 2
    )

    # =====================================
    # 13. Draw virtual LED strip
    # =====================================

    led_width = (w - 40) // TOTAL_LEDS
    led_height = 25

    start_x = 20
    start_y = h - 50

    for i in range(TOTAL_LEDS):

        x = start_x + i * led_width

        # Illuminated LEDs
        if left_led <= i <= right_led:
            color = (0, 255, 0)

        # Inactive LEDs inside controlled group
        elif CENTER - MAX_PAIRS <= i < CENTER + MAX_PAIRS:
            color = (90, 90, 90)

        # LEDs outside controlled group
        else:
            color = (30, 30, 30)

        cv2.rectangle(
            frame,
            (x, start_y),
            (x + led_width - 3, start_y + led_height),
            color,
            -1
        )

    # =====================================
    # 14. Display final frame
    # =====================================

    cv2.imshow("Stretching Light with AI", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
hands.close()
cv2.destroyAllWindows()
