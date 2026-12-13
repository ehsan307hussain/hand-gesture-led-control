
import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    rgb_frame = cv2.cvtColor(
        frame, cv2.COLOR_BGR2RGB
    )

    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:

        for hand in results.multi_hand_landmarks:

            h, w, _ = frame.shape

            for idx, landmark in enumerate(
                hand.landmark
            ):
              #if idx ==4 or idx==8 :
                print(f"Point {idx}: X={landmark.x:.3f}, Y={landmark.y:.3f}, Z={landmark.z:.3f}")
                
            
                x = int(landmark.x * w)
                y = int(landmark.y * h)

                cv2.circle(
                    frame, (x, y), 5,
                    (0, 255, 0), -1
                )

                cv2.putText(
                    frame, str(idx),
                    (x + 8, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (0, 255, 255), 1
                )

    cv2.imshow("Hand Landmark Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
hands.close()
cv2.destroyAllWindows()
