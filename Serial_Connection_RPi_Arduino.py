import cv2
import mediapipe as mp
import serial
import time
import numpy as np

arduino = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
time.sleep(2) 
URL = 'http://172.16.61.67:8080/video'

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(URL)

def detect_gesture(hand_landmarks):
    # Count fingers extended
    tips = [8, 12, 16, 20]  
    count = 0
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip-2].y:
            count += 1
    if count == 0:
        return 's'
    elif count == 1:
        return 'd'
    elif count == 2:
        return 'a' 
    elif count == 4:
        return 'w'  
    return 'x'     

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    gesture = 'x'  

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            gesture = detect_gesture(handLms)
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

    arduino.write(gesture.encode())

    cv2.imshow("Gesture Controlled Car", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        arduino.write('x'.encode()) 
        break

cap.release()
cv2.destroyAllWindows()
