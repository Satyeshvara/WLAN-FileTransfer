const SOCKET = io();
let TOKEN = null;

// --- Host ki taraf se Disconnect Signal Sunna ---
SOCKET.on('FORCE_DISCONNECT', () => {
    // Alert hata kar direct hidden UI show karenge
    document.getElementById('DISCONNECT_SCREEN').style.display = 'flex';
    SOCKET.disconnect();
});

// Real-Time Listener (Zero delay)
SOCKET.on('NEW_OFFER', (INFO) => {
    document.getElementById('OFFER_FILE_NAME').innerText = INFO.FILE_NAME;
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'flex';
    TOKEN = INFO.OFFER_ID;
});

const ACCEPT = () => {
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'none';
    window.location.href = '/download_offer';
};

const DECLINE = () => {
    document.getElementById('MAIN_MODAL_OVERLAY').style.display = 'none';
    fetch('/cancel_offer', { method: 'POST' });
    TOKEN = null;
};

const PUSH = () => {
    const PICKER = document.getElementById('USER_FILE_INPUT');
    if (PICKER.files.length === 0) return alert("Select a file first");
    
    const FILE = PICKER.files[0];
    const INDICATOR = document.getElementById('UPLOAD_STATUS_TEXT');
    INDICATOR.innerText = "Status: Awaiting approval";

    fetch('/ask_upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ FILE_NAME: FILE.name, FILE_SIZE: FILE.size })
    })
    .then(RESPONSE => RESPONSE.json())
    .then(JSON_DATA => {
        if (JSON_DATA.STATUS === 'ACCEPTED') {
            INDICATOR.innerText = "Status: Transferring...";
            const FORMDATA = new FormData(); 
            FORMDATA.append('UPLOAD_FILE', FILE);
            
            fetch('/upload', { method: 'POST', body: FORMDATA })
                .then(RESPONSE => RESPONSE.text())
                .then(SERVER_MSG => {
                    INDICATOR.innerText = "Status: " + SERVER_MSG;
                    PICKER.value = ''; // Input clear kar do success ke baad
                })
                .catch(() => INDICATOR.innerText = "Status: Failed");
        } else {
            INDICATOR.innerText = "Status: Declined by Host";
        }
    });
};