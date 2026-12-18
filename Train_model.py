import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import numpy as np

from GestureDataset import GestureDataset
from Model import HandGestureNet

if __name__ == '__main__':
    EPOCHS = 100
    BATCH_SIZE = 32


    def normalize_features(features):
        landmarks = np.array(features).reshape(21, 3)

        base = landmarks[0]
        landmarks = landmarks - base
        ref_point = landmarks[9]

        ref_distance = np.linalg.norm(ref_point)

        if ref_distance > 0:
            landmarks = landmarks / ref_distance

        return landmarks.flatten().tolist()

    df = pd.read_csv('data.csv')

    X = df.iloc[:, :-1].values
    y = df.iloc[:, -1].values

    X_normalized = np.array([normalize_features(row) for row in X])
    X_train, X_test, y_train, y_test = train_test_split(X_normalized, y, test_size=0.2, random_state=42,stratify=y)

    train_dataset = GestureDataset(X_train, y_train)
    test_dataset = GestureDataset(X_test, y_test)
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)


    model = HandGestureNet(num_classes=7)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.002, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=30, gamma=0.5)

    train_loss_history = []
    train_acc_history = []
    test_acc_history = []
    best_acc = 0.0

    print("Bắt đầu huấn luyện mô hình...")
    for epoch in range(EPOCHS):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

        for inputs, labels in train_loader:
            optimizer.zero_grad()

            outputs = model(inputs)
            loss = criterion(outputs, labels)

            loss.backward()
            optimizer.step()

            running_loss += loss.item()

            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()

        scheduler.step()
        epoch_loss = running_loss / len(train_loader)
        epoch_train_acc = 100 * correct_train / total_train

        model.eval()
        correct_test = 0
        total_test = 0
        with torch.no_grad():
            for inputs, labels in test_loader:
                outputs = model(inputs)
                _, predicted = torch.max(outputs.data, 1)
                total_test += labels.size(0)
                correct_test += (predicted == labels).sum().item()

        epoch_test_acc = 100 * correct_test / total_test



        if (epoch + 1) % 10 == 0:
            print(
                f'Epoch [{epoch + 1}/{EPOCHS}] | Loss: {epoch_loss:.4f} | Train Acc: {epoch_train_acc:.2f}% | Test Acc: {epoch_test_acc:.2f}%')
        if epoch_test_acc > best_acc:
            best_acc = epoch_test_acc
            torch.save(model.state_dict(), 'best_gesture_model.pth')
            print(f'  ---> Đã lưu model tốt nhất mới (Acc: {best_acc:.2f}%)')
        train_loss_history.append(epoch_loss)
        train_acc_history.append(epoch_train_acc)
        test_acc_history.append(best_acc)
    print(f'\n=> Độ chính xác tốt nhất trên Test: {test_acc_history[-1]:.2f}%')


    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.plot(train_acc_history, label='Train Accuracy', color='blue', linewidth=2)
    plt.plot(test_acc_history, label='Test Accuracy', color='orange', linewidth=2, linestyle='--')
    plt.title('Đồ thị Accuracy qua các Epoch')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy (%)')
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)

    plt.subplot(1, 2, 2)
    plt.plot(train_loss_history, label='Train Loss', color='red', linewidth=2)
    plt.title('Đồ thị Loss (Độ lỗi) qua các Epoch')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)

    plt.tight_layout()
    plt.show()