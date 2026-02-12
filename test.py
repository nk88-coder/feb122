import torch
import torch.nn as nn
import joblib
import numpy as np

# 1️⃣ Define the same RNN
class SmallRNN(nn.Module):
    def __init__(self, input_size=2, hidden_size=16, output_size=3):
        super().__init__()
        self.rnn = nn.RNN(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        out, _ = self.rnn(x)
        out = self.fc(out[:, -1, :])
        return out

# 2️⃣ Initialize model
model = SmallRNN()

# 3️⃣ Load weights
state_dict = joblib.load(r"C:\Users\Nishok\Desktop\severity_rnn.pkl")
model.load_state_dict(state_dict)
model.eval()  # eval mode for inference

# 4️⃣ Labels
labels = ["AVG", "SEVERE", "TOO_SEVERE"]

# 5️⃣ Generate 10 random test inputs
np.random.seed(42)
test_inputs = []
for _ in range(10):
    speed = np.random.uniform(5, 120)   # realistic speed range
    angle = np.random.uniform(0, 140)   # realistic orientation angle
    test_inputs.append([speed, angle])

# 6️⃣ Run inference
for speed, angle in test_inputs:
    input_tensor = torch.tensor([[speed, angle]], dtype=torch.float32).unsqueeze(1)  # shape (1,1,2)
    with torch.no_grad():
        output = model(input_tensor)
        probs = torch.softmax(output, dim=1)
        pred_class = torch.argmax(output, dim=1)
    print(f"Input: speed={speed:.2f}, angle={angle:.2f} -> Prediction: {labels[pred_class.item()]} | Probabilities: {probs.numpy()}")
