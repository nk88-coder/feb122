import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import joblib

# ------------------------
# 1️⃣ Prepare the data
# ------------------------
np.random.seed(42)

x1, x2, y = [], [], []

# Avg (0)
for _ in range(300):
    x1.append(np.random.uniform(5, 25))
    x2.append(np.random.uniform(5, 30))
    y.append(0)

# Severe (1)
for _ in range(300):
    x1.append(np.random.uniform(30, 60))
    x2.append(np.random.uniform(35, 70))
    y.append(1)

# Too severe (2)
for _ in range(300):
    x1.append(np.random.uniform(65, 120))
    x2.append(np.random.uniform(75, 140))
    y.append(2)

X = np.column_stack((x1, x2)).astype(np.float32)
y = np.array(y)

# Convert to torch tensors
X_tensor = torch.tensor(X).unsqueeze(1)  # (batch, seq_len=1, features=2)
y_tensor = torch.tensor(y, dtype=torch.long)

# ------------------------
# 2️⃣ Define RNN model
# ------------------------
class SmallRNN(nn.Module):
    def __init__(self, input_size=2, hidden_size=16, output_size=3):
        super().__init__()
        self.rnn = nn.RNN(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        out, _ = self.rnn(x)
        out = self.fc(out[:, -1, :])
        return out

model = SmallRNN()

# ------------------------
# 2️⃣1️⃣ Model Summary
# ------------------------
try:
    from torchinfo import summary
    print("===== Model Summary =====")
    summary(model, input_data=X_tensor, verbose=1)
except ImportError:
    print("Install torchinfo (`pip install torchinfo`) to see model summary.")

# ------------------------
# 3️⃣ Loss + optimizer
# ------------------------
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.01, weight_decay=1e-3)  # L2 regularization

# ------------------------
# 4️⃣ Training loop (5 epochs)
# ------------------------
epochs = 30
for epoch in range(epochs):
    optimizer.zero_grad()
    outputs = model(X_tensor)
    loss = criterion(outputs, y_tensor)
    loss.backward()
    optimizer.step()
    
    # Compute accuracy
    _, preds = torch.max(outputs, 1)
    acc = (preds == y_tensor).float().mean()
    
    epochs_left = epochs - (epoch + 1)
    print(f"Epoch {epoch+1}/{epochs} | Loss: {loss.item():.4f} | Accuracy: {acc.item()*100:.2f}% | Epochs left: {epochs_left}")

# ------------------------
# 5️⃣ Save model
# ------------------------
joblib.dump(model.state_dict(), r"C:\Users\Nishok\Desktop\severity_rnn.pkl")
print("RNN model trained & saved 🚀")
