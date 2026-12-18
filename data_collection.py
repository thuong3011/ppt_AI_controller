import cv2
import mediapipe as mp
import csv
import os

# Khởi tạo MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)


csv_file = 'data.csv'
samples_to_collect = 500


gesture_label = input("Nhập ID nhãn cho cử chỉ này: ")

# Tạo header cho file CSV nếu file chưa tồn tại
if not os.path.exists(csv_file):
    with open(csv_file, mode='w', newline='') as f:
        writer = csv.writer(f)
        header = []
        for i in range(21):
            header.extend([f'x{i}', f'y{i}', f'z{i}'])
        header.append('label')
        writer.writerow(header)

# Mở Webcam
cap = cv2.VideoCapture(0)
print(f"Nhấn phím 's' trên cửa sổ Webcam để BẮT ĐẦU thu thập {samples_to_collect} mẫu.")
print("Nhấn phím 'q' để THOÁT.")

is_collecting = False
collected_count = 0

while cap.isOpened():
    success, image = cap.read()
    if not success:
        continue


    image = cv2.flip(image, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    results = hands.process(image_rgb)

    cv2.putText(image, f"Label: {gesture_label} | Count: {collected_count}/{samples_to_collect}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if is_collecting else (0, 0, 255), 2)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            if is_collecting and collected_count < samples_to_collect:
                row_data = []
                for landmark in hand_landmarks.landmark:
                    row_data.extend([landmark.x, landmark.y, landmark.z])

                row_data.append(gesture_label)


                with open(csv_file, mode='a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(row_data)

                collected_count += 1

                if collected_count >= samples_to_collect:
                    print("Đã thu thập đủ dữ liệu cho cử chỉ này!")
                    is_collecting = False

    cv2.imshow('Thu thap du lieu cu chi tay', image)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('s') and not is_collecting:
        print("Bắt đầu ghi dữ liệu...")
        is_collecting = True
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()