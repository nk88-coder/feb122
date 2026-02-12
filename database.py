import sqlite3
import datetime

DB_NAME = "chat_app.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    last_active DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    
    # Create messages table with sender and receiver names
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_name TEXT NOT NULL,
                    receiver_name TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (sender_name) REFERENCES users (username),
                    FOREIGN KEY (receiver_name) REFERENCES users (username)
                )''')
    
    # Create calls table
    c.execute('''CREATE TABLE IF NOT EXISTS calls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    caller_name TEXT NOT NULL,
                    receiver_name TEXT NOT NULL,
                    status TEXT NOT NULL, -- 'ringing', 'accepted', 'rejected', 'ended'
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (caller_name) REFERENCES users (username),
                    FOREIGN KEY (receiver_name) REFERENCES users (username)
                )''')
    
    conn.commit()
    conn.close()

def add_user(username):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        # Use ON CONFLICT to update timestamp without replacing the row (keeping original creation data if any)
        c.execute("""INSERT INTO users (username, last_active) VALUES (?, ?) 
                     ON CONFLICT(username) DO UPDATE SET last_active=excluded.last_active""", 
                  (username, datetime.datetime.utcnow()))
        conn.commit()
    except Exception as e:
        print(f"Error adding user: {e}")
    finally:
        conn.close()

def get_active_users():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # customized to show all users for prototype simplicity
    c.execute("SELECT username FROM users")
    users = [row[0] for row in c.fetchall()]
    conn.close()
    return users

def send_message(sender, receiver, content):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO messages (sender_name, receiver_name, content) VALUES (?, ?, ?)", (sender, receiver, content))
    conn.commit()
    conn.close()

def get_messages(user1, user2):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''SELECT id, sender_name, content, timestamp FROM messages 
                 WHERE (sender_name = ? AND receiver_name = ?) 
                 OR (sender_name = ? AND receiver_name = ?) 
                 ORDER BY timestamp ASC''', (user1, user2, user2, user1))
    messages = [{'id': row[0], 'sender': row[1], 'content': row[2], 'timestamp': row[3]} for row in c.fetchall()]
    conn.close()
    return messages

def initiate_call(caller, receiver):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO calls (caller_name, receiver_name, status) VALUES (?, ?, 'ringing')", (caller, receiver))
    call_id = c.lastrowid
    conn.commit()
    conn.close()
    return call_id

def get_incoming_call(receiver):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Check for calls that are ringing AND created in the last 30 seconds
    limit_time = datetime.datetime.utcnow() - datetime.timedelta(seconds=30)
    c.execute("SELECT id, caller_name FROM calls WHERE receiver_name = ? AND status = 'ringing' AND timestamp > ? ORDER BY timestamp DESC LIMIT 1", (receiver, limit_time))
    row = c.fetchone()
    conn.close()
    if row:
        return {'id': row[0], 'caller': row[1]}
    return None

def update_call_status(call_id, status):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE calls SET status = ? WHERE id = ?", (status, call_id))
    conn.commit()
    conn.close()
