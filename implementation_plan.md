# Messaging & Calling Prototype Implementation Plan

## Goal Description
Create a prototype web application that allows two users to "log in" (enter their names) and simulate a call or send messages to each other. The application will use a SQLite database to store messages and call status, and the frontend will use polling to update the UI in real-time.

## User Review Required
None. This is a standard prototype implementation as requested.

## Proposed Changes

### Backend (Python/Flask)
#### [NEW] [app.py](file:///c:/Users/Nishok/Desktop/newpro/app.py)
- Flask application setup.
- Routes:
    - `/`: Login page.
    - `/chat`: Main chat interface.
    - `/api/login`: Endpoint to "login" (store user in session/DB).
    - `/api/messages`: Endpoint to get and send messages.
    - `/api/call`: Endpoint to initiate and check call status.
    - `/api/users`: Endpoint to get user list.

#### [NEW] [database.py](file:///c:/Users/Nishok/Desktop/newpro/database.py)
- SQLite database connection and schema.
- Tables:
    - `users`: id, username, online_status
    - `messages`: id, sender_id, receiver_id, content, timestamp
    - `calls`: id, caller_id, callee_id, status (ringing, active, ended), timestamp

### Frontend (HTML/CSS/JS)
#### [NEW] [templates/index.html](file:///c:/Users/Nishok/Desktop/newpro/templates/index.html)
- Simple login form asking for a username.

#### [NEW] [templates/chat.html](file:///c:/Users/Nishok/Desktop/newpro/templates/chat.html)
- Chat interface.
- List of online users.
- Chat window for messages.
- "Call" button to simulate a call.
- Incoming call notification modal.

#### [NEW] [static/css/style.css](file:///c:/Users/Nishok/Desktop/newpro/static/css/style.css)
- Styling for the application (dark mode, modern look).

#### [NEW] [static/js/main.js](file:///c:/Users/Nishok/Desktop/newpro/static/js/main.js)
- Handle login.
- Poll for new messages every few seconds.
- Poll for incoming calls.
- Handle sending messages and initiating calls.

## Verification Plan
### Manual Verification
1. Open the app in two different browser tabs/windows.
2. Log in as "User A" in one and "User B" in the other.
3. User A sends a message to User B. Verify User B sees it.
4. User A clicks "Call" for User B. Verify User B sees an incoming call notification.
5. User B "answers" the call. Verify status updates.
