# Messaging & Calling Prototype Walkthrough

## Overview
This is a simple messaging and calling prototype built with Flask (Python) and vanilla HTML/CSS/JS. It uses SQLite for data storage and polling for real-time updates.

## Prerequisites
- Python installed.
- Flask installed (`pip install flask`).

## How to Run

1.  **Open a terminal** in the project directory:
    ```bash
    cd c:\Users\Nishok\Desktop\newpro
    ```

2.  **Start the application**:
    ```bash
    python app.py
    ```

3.  **Open your browser**:
    - Go to `http://127.0.0.1:5000`

4.  **Simulate interaction**:
    - Open a **second browser window** (or Incognito mode) and go to the same URL.
    - Login as **User A** in the first window.
    - Login as **User B** in the second window.
    - **Messaging**: Select User B from User A's list and send a message.
    - **Calling**: Click the "Call" button. User B will see an incoming call popup.

## Features implemented
- **User Login**: Simple username entry.
- **Real-time Messaging**: Messages appear instantly (polling every 2s).
- **Call Simulation**: "Call" button triggers a modal on the recipient's screen (polling every 3s).
- **Database**: Stores users, messages, and calls in `chat_app.db` with readable usernames.
