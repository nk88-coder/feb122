import torch
import torch.nn as nn
import joblib
import os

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

def verify():
    # 2️⃣ Initialize model
    model = SmallRNN()

    # 3️⃣ Load weights using relative path
    model_path = "severity_rnn.pkl"
    if not os.path.exists(model_path):
        print(f"❌ Model file not found at {model_path}")
        return

    try:
        state_dict = joblib.load(model_path)
        model.load_state_dict(state_dict)
        model.eval()
        print("✅ Model loaded successfully.")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return

    # Example inputs (speed in km/h, angle in degrees)
    test_inputs = [
        [10, 10],   # should be AVG
        [45, 50],   # should be SEVERE
        [90, 100],  # should be TOO_SEVERE
    ]

    labels = ["AVG", "SEVERE", "TOO_SEVERE"]

    print("\n--- Testing Predictions ---")
    for speed, angle in test_inputs:
        input_tensor = torch.tensor([[speed, angle]], dtype=torch.float32).unsqueeze(1)  # (1,1,2)
        with torch.no_grad():
            output = model(input_tensor)
            probs = torch.softmax(output, dim=1)
            pred_class = torch.argmax(output, dim=1)
        print(f"Input: speed={speed}, angle={angle} -> Prediction: {labels[pred_class.item()]} | Probabilities: {probs.numpy()}")

if __name__ == "__main__":
    verify()
