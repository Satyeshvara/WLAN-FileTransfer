import logging
import os

from flask import Flask, Response, jsonify, render_template, request
from flask_socketio import SocketIO
from werkzeug.utils import secure_filename

import Configuration

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'Templates')
STATIC_DIR = os.path.join(BASE_DIR, 'Static')

FLASK_APP = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
SOCKET_SERVER = SocketIO(FLASK_APP, cors_allowed_origins="*", async_mode="threading")
logging.getLogger('werkzeug').setLevel(logging.ERROR)

@FLASK_APP.route('/')
def ROUTE_INDEX():
    return render_template('Index.html')

@FLASK_APP.route('/ask_upload', methods=['POST'])
def ROUTE_ASK_UPLOAD():
    REQUEST_DATA = request.json
    Configuration.UPLOAD_EVENT.clear()
    
    Configuration.GUI_QUEUE.put(('ASK_UPLOAD', REQUEST_DATA['FILE_NAME'], REQUEST_DATA['FILE_SIZE']))
    Configuration.UPLOAD_EVENT.wait() 
    
    return jsonify({"STATUS": "ACCEPTED" if Configuration.UPLOAD_DECISION else "REJECTED"})

@FLASK_APP.route('/upload', methods=['POST'])
def ROUTE_UPLOAD():
    UPLOADED_FILE = request.files.get('UPLOAD_FILE')
    
    if UPLOADED_FILE:
        SAFE_NAME = secure_filename(UPLOADED_FILE.filename)
        TARGET_PATH = os.path.join(Configuration.SAVE_DIR, SAFE_NAME)
        
        with open(TARGET_PATH, 'wb') as DISK_FILE:
            while True:
                CHUNK_DATA = UPLOADED_FILE.stream.read(Configuration.OPTIMAL_CHUNK_SIZE)
                if not CHUNK_DATA: break
                DISK_FILE.write(CHUNK_DATA)
        
        return "Transfer Success", 200
    
    return "Transfer Failed", 400

def GENERATE_FILE_CHUNKS(FILE_PATH):
    try:
        with open(FILE_PATH, 'rb') as DISK_FILE:
            while True:
                CHUNK_DATA = DISK_FILE.read(Configuration.OPTIMAL_CHUNK_SIZE)
                if not CHUNK_DATA: break
                yield CHUNK_DATA
    except GeneratorExit:
        logging.warning(f"Transfer aborted by client for {os.path.basename(FILE_PATH)}")

@FLASK_APP.route('/download_offer')
def ROUTE_DOWNLOAD_OFFER():
    if Configuration.CURRENT_OFFER and os.path.exists(Configuration.CURRENT_OFFER['FILE_PATH']):
        TARGET_PATH = Configuration.CURRENT_OFFER['FILE_PATH']
        FILE_NAME = Configuration.CURRENT_OFFER['FILE_NAME']
        
        Configuration.CURRENT_OFFER = None
        
        return Response(GENERATE_FILE_CHUNKS(TARGET_PATH), headers={
            'Content-Disposition': f'attachment; filename="{FILE_NAME}"',
            'Content-Type': 'application/octet-stream'
        })
        
    return "Not Found", 404

@FLASK_APP.route('/cancel_offer', methods=['POST'])
def ROUTE_CANCEL_OFFER():
    Configuration.CURRENT_OFFER = None
    return "Declined", 200