const SOCKET_CONNECTION = io();
let CURRENT_OFFER_ID = null;

// --- NEW: Host ki taraf se Disconnect Signal Sunna ---
SOCKET_CONNECTION.on('FORCE_DISCONNECT', () => {
    alert("Host PC has disconnected you.");
    SOCKET_CONNECTION.disconnect(); // Socket connection tod do
    
    // UI ko ek Disconnected state mein badal do
    document.body.innerHTML = `
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 80vh; padding: 20px;">
            <h2 style="color: #d13438; margin-bottom: 10px;">Disconnected ❌</h2>
            <p style="color: #5f6368; text-align: center;">The host has closed your connection to the server.</p>
            <button onclick="location.reload()" style="margin-top: 20px; padding: 10px 24px; background: #1a73e8; color: white; border: none; border-radius: 4px; font-size: 14px; font-weight: 500; cursor: pointer;">Try Reconnecting</button>
        </div>
    `;
});

// Real-Time Listener (Zero delay)
SOCKET_CONNECTION.on('NEW_OFFER', (OFFER_DATA) => {
    document.getElementById('OFFER_FILE_NAME').innerText = OFFER_DATA.FILE_NAME;
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'flex';
    CURRENT_OFFER_ID = OFFER_DATA.OFFER_ID;
});

const ACCEPT_FILE_OFFER = () => {
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'none';
    window.location.href = '/download_offer';
};

const DECLINE_FILE_OFFER = () => {
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'none';
    fetch('/cancel_offer', { method: 'POST' });
    CURRENT_OFFER_ID = null;
};

const INITIATE_UPLOAD = () => {
    const INPUT_ELEMENT = document.getElementById('USER_FILE_INPUT');
    if (INPUT_ELEMENT.files.length === 0) return alert("Select a file first");
    
    const TARGET_FILE = INPUT_ELEMENT.files[0];
    const STATUS_ELEMENT = document.getElementById('UPLOAD_STATUS_TEXT');
    STATUS_ELEMENT.innerText = "Status: Awaiting approval";

    fetch('/ask_upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ FILE_NAME: TARGET_FILE.name, FILE_SIZE: TARGET_FILE.size })
    })
    .then(NETWORK_RESPONSE => NETWORK_RESPONSE.json())
    .then(JSON_RESULT => {
        if (JSON_RESULT.STATUS === 'ACCEPTED') {
            STATUS_ELEMENT.innerText = "Status: Transferring...";
            const FORM_DATA_OBJ = new FormData(); 
            FORM_DATA_OBJ.append('UPLOAD_FILE', TARGET_FILE);
            
            fetch('/upload', { method: 'POST', body: FORM_DATA_OBJ })
                .then(UPLOAD_RESPONSE => UPLOAD_RESPONSE.text())
                .then(SERVER_MSG => {
                    STATUS_ELEMENT.innerText = "Status: " + SERVER_MSG;
                    INPUT_ELEMENT.value = ''; // Input clear kar do success ke baad
                })
                .catch(() => STATUS_ELEMENT.innerText = "Status: Failed");
        } else {
            STATUS_ELEMENT.innerText = "Status: Declined by Host";
        }
    });
};