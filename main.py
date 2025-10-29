import cv2
import importlib
import time
import math

try:
    HandDetector = importlib.import_module('cvzone.HandTrackingModule').HandDetector
    print("✅ Using cvzone HandDetector")
except Exception:
    print("⚠️ Fallback mode — cvzone not found.")
    class HandDetector:
        def __init__(self, detectionCon=0.8, maxHands=2):
            self.detectionCon = detectionCon
            self.maxHands = maxHands
        def findHands(self, frame):
            return [], frame

time.sleep(10)
cap = cv2.VideoCapture(0)
print(cap)
detector = HandDetector(detectionCon=0.8, maxHands=2)
s=set()
hm={}
while True:
    success, frame = cap.read()

    if not success:
        print("❌ Cannot access webcam.")
        break
    h, w, _ = frame.shape
    frame = cv2.flip(frame, 1)

    hands, _ = detector.findHands(frame,draw=False)

    if hands:
        for i, hand in enumerate(hands):
            lmList = hand["lmList"]
            handType = hand["type"]
            x, y, z = lmList[8]
            x1, y1, _ = lmList[8]
            x2, y2, _ = lmList[4]   
            text="iiiiii"
            font=cv2.FONT_HERSHEY_TRIPLEX
            font_scale=0.8
            thickness=3
            color=(255,255,255)
            (text_width,text_height),_=cv2.getTextSize(text,font,font_scale,thickness)
            text_x = x1 + (x2 - x1 - text_width) // 2
            text_y = y1 + (y2 - y1 + text_height) // 2
            if handType=='Right':
                hm["Right"]=[x,y]
            if handType=='Left':
                hm['Left']=[x,y]
            s.add(handType)  # Fingertip 20 is the pinky tip
            if len(s)==2:
                cv2.rectangle(frame,(hm['Right'][0],hm['Right'][1]),(hm['Left'][0],hm['Left'][1]),(0,0,255),2)
                (text_width,text_height),_=cv2.getTextSize(text,font,font_scale,thickness)
                text_x = hm['Right'][0] + (hm['Left'][0] - hm['Right'][0] - text_width) // 2
                text_y = hm['Right'][1] + (hm['Left'][1] - hm['Right'][1] + text_height) // 2
                cv2.putText(frame, text, (text_x, text_y), font, font_scale, color, thickness)
                s=set()
    # Add on-screen keyboard drawing
    # --- On-screen keyboard ---
        # --- On-screen keyboard (properly aligned) ---
        # --- On-screen keyboard (with typing display) ---
    keyboard = [
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
        ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
        ['Z', 'X', 'C', 'V', 'B', 'N', 'M']
    ]

    key_width = 80
    key_height = 80
    key_spacing_x = 10
    key_spacing_y = 20
    start_y = 150  # Move keyboard lower
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 2
    thickness = 3

    # --- Display typed text at top ---
    if 'typed_text' not in locals():
        typed_text = ""

    cv2.putText(frame, typed_text, (100, 80), font, 2.5, (0, 255, 255), 5)

    pressed_key = None

    for row_idx, row in enumerate(keyboard):
        total_row_width = len(row) * key_width + (len(row) - 1) * key_spacing_x
        start_x = (w - total_row_width) // 2
        y1 = start_y + row_idx * (key_height + key_spacing_y)

        for key_idx, key in enumerate(row):
            x1 = start_x + key_idx * (key_width + key_spacing_x)
            x2 = x1 + key_width
            y2 = y1 + key_height

            rect_color = (255, 255, 255)
            text_color = (255, 255, 255)

            if hands:
                for hand in hands:
                    lmList = hand["lmList"]
                    x, y, _ = lmList[8]
                    if x1 < x < x2 and y1 < y < y2:
                        rect_color = (0, 255, 0)
                        text_color = (0, 0, 0)
                        x2_t, y2_t, _ = lmList[4]
                        dist = math.hypot(x - x2_t, y - y2_t)
                        if dist < 40:
                            pressed_key = key
                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), -1)
                            cv2.putText(frame, key, (x1 + 12, y1 + 58), font, 2, (0, 0, 0), 5)
                            print(f"Key '{key}' clicked!")
                            # if len(typed_text) == 0 or typed_text[-1] != key:
                            typed_text += key
                            time.sleep(1)  # prevent multiple rapid clicks

            cv2.rectangle(frame, (x1, y1), (x2, y2), rect_color, 2)
            (text_width, text_height), _ = cv2.getTextSize(key, font, font_scale, thickness)
            text_x = x1 + (key_width - text_width) // 2
            text_y = y1 + (key_height + text_height) // 2 - 10
            cv2.putText(frame, key, (text_x, text_y), font, font_scale, text_color, thickness)
    # Display the video
    cv2.imshow("Hand Detection", frame)
    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()
cv2.waitKey(1)