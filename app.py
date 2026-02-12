from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import database
import os
import joblib
import requests
import torch
import torch.nn as nn

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_prototype'

# Initialize database
database.init_db()

# Disable Flask's default request logging
import logging
log = logging.getLogger('werkzeug')
log.disabled = True
app.logger.disabled = True

# Define the RNN Architecture
class SmallRNN(nn.Module):
    def __init__(self, input_size=2, hidden_size=16, output_size=3):
        super().__init__()
        self.rnn = nn.RNN(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        out, _ = self.rnn(x)
        out = self.fc(out[:, -1, :])
        return out

# Load Severity RNN Model
MODEL_PATH = "severity_rnn.pkl"
severity_model = SmallRNN()
if os.path.exists(MODEL_PATH):
    try:
        state_dict = joblib.load(MODEL_PATH)
        severity_model.load_state_dict(state_dict)
        severity_model.eval()
        print("✅ Severity RNN Model Loaded successfully.")
    except Exception as e:
        print(f"❌ Error loading model: {e}")

SEVERITY_LABELS = ["AVG", "SEVERE", "TOO_SEVERE"]

# Global store for latest sensor data (GPS and Speed)
latest_sensor_data = {
    'lat': "28.613900",
    'lon': "77.209000",
    'speed': "0.0"
}

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('chat'))
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    if username:
        session['username'] = username
        database.add_user(username)
        return redirect(url_for('chat'))
    return redirect(url_for('index'))

@app.route('/chat')
def chat():
    if 'username' not in session:
        return redirect(url_for('index'))
    return render_template('chat.html', username=session['username'])

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/api/users')
def get_users():
    users = database.get_active_users()
    current_user = session.get('username')
    if current_user in users:
        users.remove(current_user)
    return jsonify(users)

@app.route('/api/messages', methods=['GET', 'POST'])
def messages():
    if 'username' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    if request.method == 'POST':
        data = request.json
        receiver = data.get('receiver')
        content = data.get('content')
        sender = session['username']
        database.send_message(sender, receiver, content)
        return jsonify({'status': 'success'})
    
    # GET messages
    receiver = request.args.get('contact')
    sender = session['username']
    if not receiver:
        return jsonify([])
    
    msgs = database.get_messages(sender, receiver)
    return jsonify(msgs)

@app.route('/api/call', methods=['POST'])
def call():
    if 'username' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    action = data.get('action') 
    
    if action == 'initiate':
        receiver = data.get('receiver')
        sender = session['username']
        call_id = database.initiate_call(sender, receiver)
        return jsonify({'status': 'calling', 'call_id': call_id})
    
    elif action == 'check':
        # Check for incoming calls
        receiver = session['username']
        incoming = database.get_incoming_call(receiver)
        if incoming:
            return jsonify({'status': 'incoming', 'caller': incoming['caller'], 'call_id': incoming['id']})
        return jsonify({'status': 'none'})

    elif action == 'update':
        call_id = data.get('call_id')
        status = data.get('status') # accepted, rejected, ended
        database.update_call_status(call_id, status)
        return jsonify({'status': 'updated'})

    return jsonify({'error': 'Invalid action'}), 400

@app.route('/api/help', methods=['POST'])
def help_emergency():
    # Ensure sender and receiver exist
    sender = "Emergency"
    receiver = "nk2"
    
    # Register them just in case (to satisfy Foreign Key)
    database.add_user(sender)
    database.add_user(receiver) # Ensures nk2 exists if not already (though user said it is)
    
    # Send "HELP" message
    database.send_message(sender, receiver, "emergency help needed")
    
    # Initiate Call
    call_id = database.initiate_call(sender, receiver)
    
    return jsonify({'status': 'emergency_triggered', 'call_id': call_id})

@app.route('/api/predict', methods=['POST'])
def predict():
    if not severity_model:
        return jsonify({'error': 'Model not loaded on server. Check severity_model.pkl path.'}), 500
    
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    speed = data.get('speed')
    angle = data.get('angle')
    lat = data.get('lat')
    lon = data.get('lon')
    
    if speed is None or angle is None:
        return jsonify({'error': 'Missing speed or angle parameters'}), 400
    
    try:
        # Predict using the loaded RNN model
        # Input shape expected by SmallRNN: (batch, seq_len=1, features=2)
        input_tensor = torch.tensor([[float(speed), float(angle)]], dtype=torch.float32).unsqueeze(1)
        
        with torch.no_grad():
            output = severity_model(input_tensor)
            pred_idx = torch.argmax(output, dim=1).item()
            
        severity = SEVERITY_LABELS[pred_idx]
        
        # Geocoding logic
        address = "Unknown Location"
        if lat is not None and lon is not None:
            try:
                # Nominatim requires a User-Agent header
                geo_url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
                resp = requests.get(geo_url, headers={'User-Agent': 'SafeRideApp/1.0'}, timeout=5)
                if resp.status_code == 200:
                    geo_data = resp.json()
                    address = geo_data.get('display_name', "Location not found")
            except Exception as geo_err:
                print(f"Geocoding error: {geo_err}")
                address = f"Error fetching address ({lat}, {lon})"

        # Format the message for the dashboard alert feed
        msg_content = f"Accident Alert! Status: {severity} | Speed: {speed} km/h | Impact Angle: {angle}° | Location: {address}"
        
        # Send message from "Emergency" to the current logged-in user (or nk2 as a default monitor)
        # To ensure it shows up in the 'Recent Alerts' feed which polls /api/messages?contact=Emergency
        sender = "Emergency"
        
        # We'll use "nk2" as the primary receiver for hardware-triggered events
        # as mentioned in previous discussions, or the session user if available
        receiver = session.get('username', 'nk2') 
        
        database.add_user(sender)
        database.send_message(sender, receiver, msg_content)
        
        return jsonify({
            'status': 'success',
            'severity': severity,
            'address': address,
            'message': msg_content
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/gps_speed', methods=['POST'])
def update_gps_speed():
    global latest_sensor_data
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    latest_sensor_data['lat'] = str(data.get('lat', latest_sensor_data['lat']))
    latest_sensor_data['lon'] = str(data.get('lon', latest_sensor_data['lon']))
    latest_sensor_data['speed'] = str(data.get('speed', latest_sensor_data['speed']))
    
    return jsonify({'status': 'updated', 'data': latest_sensor_data})

@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    global latest_sensor_data
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Update latest sensor data with telemetry
    latest_sensor_data['speed'] = str(data.get('speed', latest_sensor_data['speed']))
    latest_sensor_data['lat'] = str(data.get('lat', latest_sensor_data['lat']))
    latest_sensor_data['lon'] = str(data.get('lon', latest_sensor_data['lon']))
    
    print(f"📡 Telemetry Received: Speed={latest_sensor_data['speed']}, Lat={latest_sensor_data['lat']}, Lon={latest_sensor_data['lon']}")
    return jsonify({'status': 'telemetry_received', 'data': latest_sensor_data})

@app.route('/api/sensor_status', methods=['GET'])
def get_sensor_status():
    global latest_sensor_data
    return jsonify(latest_sensor_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
