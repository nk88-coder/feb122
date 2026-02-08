let currentChatUser = null;
let pollInterval = null;

function fetchUsers() {
    fetch('/api/users')
        .then(response => response.json())
        .then(users => {
            const list = document.getElementById('users-list');
            list.innerHTML = '';
            users.forEach(user => {
                const div = document.createElement('div');
                div.className = 'user-item';
                div.textContent = user;
                div.onclick = () => selectUser(user);
                list.appendChild(div);
            });
        });
}

function selectUser(user) {
    currentChatUser = user;
    document.getElementById('chat-with').textContent = 'Chat with ' + user;
    document.getElementById('message-input').disabled = false;
    document.getElementById('send-btn').disabled = false;
    document.getElementById('call-btn').style.display = 'block';

    // Highlight active user
    document.querySelectorAll('.user-item').forEach(el => {
        el.classList.remove('active');
        if (el.textContent === user) el.classList.add('active');
    });

    fetchMessages();
}

function sendMessage() {
    const input = document.getElementById('message-input');
    const content = input.value;
    if (!content || !currentChatUser) return;

    fetch('/api/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ receiver: currentChatUser, content: content })
    }).then(() => {
        input.value = '';
        fetchMessages();
    });
}

function fetchMessages() {
    if (!currentChatUser) return;

    fetch(`/api/messages?contact=${currentChatUser}`)
        .then(response => response.json())
        .then(messages => {
            const msgContainer = document.getElementById('messages');
            msgContainer.innerHTML = '';
            messages.forEach(msg => {
                const div = document.createElement('div');
                div.className = `message ${msg.sender === currentChatUser ? 'received' : 'sent'}`;
                div.textContent = msg.content;
                msgContainer.appendChild(div);
            });
        });
}

function initiateCall() {
    if (!currentChatUser) return;
    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'initiate', receiver: currentChatUser })
    }).then(res => res.json())
        .then(data => {
            alert('Calling ' + currentChatUser + '...');
        });
}

function pollCalls() {
    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'check' })
    }).then(res => res.json())
        .then(data => {
            if (data.status === 'incoming') {
                const modal = document.getElementById('call-modal');
                document.getElementById('caller-name').textContent = data.caller;
                modal.style.display = 'block';

                // Store call ID for response
                modal.dataset.callId = data.call_id;
            }
        });
}

function answerCall() {
    const modal = document.getElementById('call-modal');
    const callId = modal.dataset.callId;

    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'update', call_id: callId, status: 'accepted' })
    }).then(() => {
        modal.style.display = 'none';
        alert('Call connected!');
    });
}

function rejectCall() {
    const modal = document.getElementById('call-modal');
    const callId = modal.dataset.callId;

    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'update', call_id: callId, status: 'rejected' })
    }).then(() => {
        modal.style.display = 'none';
    });
}

function logout() {
    window.location.href = '/logout';
}

// Polling
setInterval(fetchUsers, 5000);
setInterval(fetchMessages, 2000); // Poll messages every 2s
setInterval(pollCalls, 3000); // Poll calls every 3s

fetchUsers();
