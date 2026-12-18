import torch.nn as nn

class HandGestureNet(nn.Module):
    def __init__(self, num_classes=7):
        super(HandGestureNet, self).__init__()
        self.block1 = self._make_block(3,32,3)
        self.block2 = self._make_block(32,64,3)
        self.block3 = self._make_block(64,128,3)

        self.pool = nn.MaxPool1d(2,2)
        self.dropout = nn.Dropout(0.3)

        self.fc = nn.Sequential(
            nn.Linear(128 * 5,128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128,num_classes),
        )

    def _make_block(self,in_channels, out_channels, kernel_size, stride = 1, padding=1):
        return nn.Sequential(
            nn.Conv1d(in_channels = in_channels, out_channels = out_channels, kernel_size = kernel_size, stride=stride, padding=padding),
            nn.BatchNorm1d(out_channels),
            nn.ReLU()
        )

    def forward(self, x):
        batch_size = x.size(0)
        x = x.view(batch_size, 21,3).transpose(1, 2)
        x = self.block1(x)
        x = self.pool(x)
        x = self.block2(x)
        x = self.pool(x)
        x = self.block3(x)

        x = x.flatten(1)
        x = self.dropout(x)

        x = self.fc(x)

        return x