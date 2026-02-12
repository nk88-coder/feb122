// Load acknowledged alerts from localStorage to persist across refreshes
let acknowledgedAlerts = new Set(JSON.parse(localStorage.getItem('acknowledgedAlerts') || '[]'));
let currentAlertId = null;

// --- User Management ---

function fetchUsers() {
    fetch('/api/users')
        .then(response => response.json())
        .then(users => {
            const listContainer = document.getElementById('users-list-container');
            if (!listContainer) return;

            listContainer.innerHTML = '';

            if (users.length === 0) {
                listContainer.innerHTML = '<p style="color:#666; text-align:center;">No contacts found.</p>';
                return;
            }

            users.forEach(user => {
                // Create contact item matching the new design
                const div = document.createElement('div');
                div.className = 'contact-item';

                div.innerHTML = `
                    <div class="contact-info">
                        <strong>${user}</strong>
                        <span>+91 XXXXX XXXXX</span> <!-- Placeholder as backend doesn't provide phone -->
                        <span class="contact-tag">Emergency</span>
                    </div>
                    <div class="contact-actions">
                        <button onclick="initiateCall('${user}')" class="btn-call">
                            <i class="fas fa-phone-alt"></i> Call
                        </button>
                        <button class="btn-remove">Remove</button>
                    </div>
                `;

                listContainer.appendChild(div);
            });
        })
        .catch(err => console.error("Error fetching users:", err));
}

// --- Call Functionality ---

function initiateCall(username) {
    if (!username) return;

    // UI Feedback
    alert('Calling ' + username + '...');

    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'initiate', receiver: username })
    }).then(res => res.json())
        .then(data => {
            console.log("Call initiated result:", data);
        })
        .catch(err => console.error("Error initiating call:", err));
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
                if (modal) {
                    document.getElementById('caller-name').textContent = data.caller;
                    document.getElementById('call-status').textContent = "Incoming Call...";
                    modal.style.display = 'block';

                    // Store call ID for response
                    modal.dataset.callId = data.call_id;
                }
            }
        })
        .catch(err => console.error("Error polling calls:", err));
}

function answerCall() {
    const modal = document.getElementById('call-modal');
    if (!modal) return;

    const callId = modal.dataset.callId;

    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'update', call_id: callId, status: 'accepted' })
    }).then(() => {
        // Update UI to show 'Connected' or similar, for now just alert and close
        // In a real app we might show a call timer UI
        document.getElementById('call-status').textContent = "Connected";
        setTimeout(() => {
            modal.style.display = 'none';
        }, 1000);

        console.log('Call connected!');
    });
}

function rejectCall() {
    const modal = document.getElementById('call-modal');
    if (!modal) return;

    const callId = modal.dataset.callId;

    fetch('/api/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'update', call_id: callId, status: 'rejected' })
    }).then(() => {
        modal.style.display = 'none';
        console.log('Call rejected.');
    });
}

function logout() {
    window.location.href = '/logout';
}

// --- Alert Feed Logic ---

function fetchEmergencyMessages() {
    // We poll messages from the "Emergency" user which is used in /api/help
    fetch('/api/messages?contact=Emergency')
        .then(response => response.json())
        .then(messages => {
            const alertsContainer = document.getElementById('alerts-container');
            if (!alertsContainer) return;

            // Keep only the static "System Test Successful" if there are no real alerts
            // Or just prepend new alerts to the top

            // Clear current list to re-render (simplest approach for a prototype)
            alertsContainer.innerHTML = '';

            // Re-add the base success message logic or just show all messages
            if (messages.length === 0) {
                alertsContainer.innerHTML = `
                    <div class="contact-item">
                        <div class="contact-info">
                            <strong style="color: var(--accent-color);"><i class="fas fa-check-circle"></i> System Test Successful</strong>
                            <span>All sensors functioning properly</span>
                        </div>
                        <span style="font-size:0.8rem; color:#666;">System Init</span>
                    </div>
                `;
                return;
            }

            // Render messages in reverse chronological order (newest at top)
            messages.reverse().forEach(msg => {
                const isEmergency = msg.content.toLowerCase().includes('emergency') || msg.content.toLowerCase().includes('help');
                const isSevere = msg.content.includes('SEVERE') || msg.content.includes('TOO_SEVERE');

                const div = document.createElement('div');
                div.className = 'contact-item';
                div.innerHTML = `
                    <div class="contact-info">
                        <strong style="color: ${isEmergency || isSevere ? 'var(--danger-color)' : 'var(--accent-color)'};">
                            <i class="fas ${isEmergency || isSevere ? 'fa-exclamation-triangle' : 'fa-info-circle'}"></i> 
                            ${isSevere ? 'Severe Accident' : (isEmergency ? 'Emergency Alert' : 'System Update')}
                        </strong>
                        <span>${msg.content}</span>
                    </div>
                    <span style="font-size:0.8rem; color:#666;">Just Now</span>
                `;
                alertsContainer.appendChild(div);

                // Show Modal for Severe accidents IF NOT already acknowledged AND is from the last 5 minutes
                if (isSevere && !acknowledgedAlerts.has(msg.id)) {
                    const msgTime = new Date(msg.timestamp + "Z"); // Treat as UTC
                    const now = new Date();
                    const diffMinutes = (now - msgTime) / 1000 / 60;

                    if (diffMinutes < 5) {
                        if (document.getElementById('emergency-modal').style.display !== 'block') {
                            currentAlertId = msg.id;
                            document.getElementById('emergency-detail').textContent = msg.content;
                            document.getElementById('emergency-modal').style.display = 'block';
                        }
                    }
                }
            });
        })
        .catch(err => console.error("Error fetching emergency messages:", err));
}

function fetchSensorStatus() {
    fetch('/api/sensor_status')
        .then(response => response.json())
        .then(data => {
            const speedEl = document.getElementById('speed-value');
            const latEl = document.getElementById('lat-value');
            const lonEl = document.getElementById('lon-value');

            if (speedEl) speedEl.textContent = data.speed;
            if (latEl) latEl.textContent = data.lat;
            if (lonEl) lonEl.textContent = data.lon;
        })
        .catch(err => console.error("Error fetching sensor status:", err));
}

function closeEmergencyModal() {
    if (currentAlertId) {
        acknowledgedAlerts.add(currentAlertId);
        // Persist to localStorage
        localStorage.setItem('acknowledgedAlerts', JSON.stringify(Array.from(acknowledgedAlerts)));
        currentAlertId = null;
    }
    document.getElementById('emergency-modal').style.display = 'none';
}

// --- Initialization ---

// Polling
setInterval(fetchUsers, 5000);
setInterval(pollCalls, 3000); // Poll calls every 3s
setInterval(fetchEmergencyMessages, 4000); // Poll emergency messages every 4s
setInterval(fetchSensorStatus, 1000); // Poll sensor status every 1s for "continuous" tracking

// We are not polling chat messages anymore as there is no chat UI.

// --- Three.js 3D Helmet Visualization ---

function init3DHelmet() {
    const container = document.getElementById('helmet-canvas-container');
    if (!container) return;

    const width = container.clientWidth;
    const height = container.clientHeight;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });

    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    // Group to hold all parts of the "helmet"
    const helmetGroup = new THREE.Group();
    scene.add(helmetGroup);

    // Main Head/Helmet Sphere
    const geometry = new THREE.IcosahedronGeometry(1, 1); // Low poly wireframe look
    const material = new THREE.MeshBasicMaterial({
        color: 0x10b981,
        wireframe: true,
        transparent: true,
        opacity: 0.4
    });
    const mainHelmet = new THREE.Mesh(geometry, material);
    helmetGroup.add(mainHelmet);

    // Inner Core Glow
    const innerGeom = new THREE.IcosahedronGeometry(0.7, 1);
    const innerMat = new THREE.MeshBasicMaterial({
        color: 0x06b6d4,
        wireframe: true,
        transparent: true,
        opacity: 0.2
    });
    const innerHelmet = new THREE.Mesh(innerGeom, innerMat);
    helmetGroup.add(innerHelmet);

    // Outer Ring (Diagnostic Ring)
    const ringGeom = new THREE.TorusGeometry(1.5, 0.02, 16, 100);
    const ringMat = new THREE.MeshBasicMaterial({
        color: 0x10b981,
        transparent: true,
        opacity: 0.3
    });
    const ring = new THREE.Mesh(ringGeom, ringMat);
    ring.rotation.x = Math.PI / 2;
    helmetGroup.add(ring);

    // Dots/Points for technical look
    const pointsGeom = new THREE.IcosahedronGeometry(1.1, 2);
    const pointsMat = new THREE.PointsMaterial({
        color: 0xffffff,
        size: 0.02,
        transparent: true,
        opacity: 0.5
    });
    const points = new THREE.Points(pointsGeom, pointsMat);
    helmetGroup.add(points);

    camera.position.z = 3;

    function animate() {
        requestAnimationFrame(animate);

        helmetGroup.rotation.y += 0.005;
        helmetGroup.rotation.z += 0.002;

        ring.rotation.z -= 0.01;
        points.rotation.y -= 0.002;

        renderer.render(scene, camera);
    }

    animate();

    // Handle Resize
    window.addEventListener('resize', () => {
        const newWidth = container.clientWidth;
        const newHeight = container.clientHeight;
        camera.aspect = newWidth / newHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(newWidth, newHeight);
    });
}

// Initial fetch
document.addEventListener('DOMContentLoaded', () => {
    fetchUsers();
    fetchEmergencyMessages();
    fetchSensorStatus();
    init3DHelmet(); // Initialize 3D Helmet
});
