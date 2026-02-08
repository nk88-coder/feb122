from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import database
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_prototype'

# Initialize database
database.init_db()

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
    database.send_message(sender, receiver, "send")
    
    # Initiate Call
    call_id = database.initiate_call(sender, receiver)
    
    return jsonify({'status': 'emergency_triggered', 'call_id': call_id})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
