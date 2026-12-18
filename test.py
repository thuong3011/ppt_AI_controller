import cv2
import mediapipe as mp
import torch
import torch.nn.functional as F
import time
import math
import numpy as np
import pyautogui
import win32com.client
from collections import deque, Counter
from Model import HandGestureNet

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0
screen_w, screen_h = pyautogui.size()

smooth_factor = 3
ploc_x, ploc_y = 0, 0
prediction_history = deque(maxlen=5)


current_stable_action = 'neutral'
pending_action = 'neutral'
action_start_time = 0
confirm_delay = 0.7

try:
    ppt_app = win32com.client.GetActiveObject("PowerPoint.Application")
    print("Đã kết nối thành công với PowerPoint!")
except:
    print("LỖI: Không tìm thấy PowerPoint! Vui lòng mở file PPT lên trước và nhấn F5.")
    exit()

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8, min_tracking_confidence=0.8)
mp_draw = mp.solutions.drawing_utils

model = HandGestureNet(num_classes=7)
model.load_state_dict(torch.load('best_gesture_model.pth'))
model.eval()

GESTURE_MAP = {0: 'next', 1: 'prev', 2: 'stop', 3: 'neutral', 4: 'pointer', 5: 'zoom_in', 6: 'zoom_out'}
last_action_time = 0
cooldown_seconds = 1.0
zoom_cooldown = 0.8

cap = cv2.VideoCapture(0)
cam_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
cam_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


def normalize_features(features):
    landmarks = np.array(features).reshape(21, 3)
    base = landmarks[0]
    landmarks = landmarks - base
    ref_point = landmarks[9]
    ref_distance = np.linalg.norm(ref_point)
    if ref_distance > 0:
        landmarks = landmarks / ref_distance
    return landmarks.flatten().tolist()


while True:
    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            features = []
            for lm in hand_landmarks.landmark:
                features.extend([lm.x, lm.y, lm.z])

            features = normalize_features(features)
            input_tensor = torch.tensor([features], dtype=torch.float32)

            with torch.no_grad():
                outputs = model(input_tensor)
                probabilities = F.softmax(outputs, dim=1)
                max_prob, predicted = torch.max(probabilities, 1)
                action_idx = predicted.item()
                confidence = max_prob.item()

            if confidence > 0.75:
                prediction_history.append(action_idx)
            else:
                prediction_history.append(3)  # Neutral

            vote_counts = Counter(prediction_history)
            smoothed_idx = vote_counts.most_common(1)[0][0]
            raw_action = GESTURE_MAP.get(smoothed_idx, 'neutral')

            # Luật hình học
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            pinky_mcp = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_MCP]
            thumb_open_dist = math.hypot(thumb_tip.x - pinky_mcp.x, thumb_tip.y - pinky_mcp.y)

            if raw_action in ['zoom_in', 'zoom_out'] and thumb_open_dist < 0.15:
                raw_action = 'pointer'

            current_time = time.time()


            if raw_action == 'neutral':
                current_stable_action = 'neutral'
                pending_action = 'neutral'
            else:
                if raw_action != current_stable_action:
                    if raw_action != pending_action:
                        pending_action = raw_action
                        action_start_time = current_time
                    elif current_time - action_start_time > confirm_delay:
                        current_stable_action = raw_action
                else:
                    pending_action = raw_action


            if raw_action != 'neutral' and raw_action != current_stable_action:
                cv2.putText(frame, f'WAITING: {raw_action.upper()}...', (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                            (0, 255, 255), 2)
            else:
                cv2.putText(frame, f'ACTIVE: {current_stable_action.upper()} ({confidence * 100:.0f}%)', (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)



            action = current_stable_action

            idx_finger = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            cx, cy = int(idx_finger.x * cam_w), int(idx_finger.y * cam_h)

            try:
                slide_show = ppt_app.ActivePresentation.SlideShowWindow.View

                if action == 'pointer':
                    screen_x = np.interp(cx, (0, cam_w), (0, screen_w))
                    screen_y = np.interp(cy, (0, cam_h), (0, screen_h))
                    cloc_x = ploc_x + (screen_x - ploc_x) / smooth_factor
                    cloc_y = ploc_y + (screen_y - ploc_y) / smooth_factor

                    slide_show.LaserPointerEnabled = True
                    pyautogui.moveTo(cloc_x, cloc_y)
                    ploc_x, ploc_y = cloc_x, cloc_y
                else:
                    slide_show.LaserPointerEnabled = False

                if action == 'zoom_in':
                    if current_time - last_action_time > zoom_cooldown:
                        pyautogui.keyDown('ctrl')
                        time.sleep(0.01)
                        pyautogui.scroll(150)
                        time.sleep(0.01)
                        pyautogui.keyUp('ctrl')
                        last_action_time = current_time

                elif action == 'zoom_out':
                    if current_time - last_action_time > zoom_cooldown:
                        pyautogui.keyDown('ctrl')
                        time.sleep(0.01)
                        pyautogui.scroll(-150)
                        time.sleep(0.01)
                        pyautogui.keyUp('ctrl')
                        last_action_time = current_time

                elif action in ['next', 'prev', 'stop']:
                    if current_time - last_action_time > cooldown_seconds:
                        if action == 'next':
                            slide_show.Next()
                        elif action == 'prev':
                            slide_show.Previous()
                        elif action == 'stop':
                            slide_show.Stop()
                        last_action_time = current_time

            except Exception as e:
                pass

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    cv2.imshow('Camera - Hand Tracking', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()