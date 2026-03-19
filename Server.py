import logging
import os

from flask import Flask, Response, jsonify, render_template, request
from flask_socketio import SocketIO
from werkzeug.utils import secure_filename

import Configuration

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'Templates')
STATIC_DIR = os.path.join(BASE_DIR, 'Static')

API = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
SOCKETS = SocketIO(API, cors_allowed_origins="*", async_mode="threading")
logging.getLogger('werkzeug').setLevel(logging.ERROR)

@API.route('/')
def ROUTE_INDEX():
    return render_template('Index.html')

@API.route('/ask_upload', methods=['POST'])
def REQUEST():
    PAYLOAD = request.json
    CLIENT_IP = request.remote_addr
    
    # ID Mismatch Fix: secure_filename apply kiya gaya hai
    SAFE_FILENAME = secure_filename(PAYLOAD['FILE_NAME'])
    TRANSFER_ID = f"{CLIENT_IP}_{SAFE_FILENAME}"
    
    Configuration.TRIGGER.clear()
    
    Configuration.TASKS.put(('ASK_UPLOAD', SAFE_FILENAME, PAYLOAD['FILE_SIZE'], CLIENT_IP, TRANSFER_ID))
    Configuration.TRIGGER.wait() 
    
    return jsonify({"STATUS": "ACCEPTED" if Configuration.CONSENT else "REJECTED"})

@API.route('/upload', methods=['POST'])
def ROUTE_UPLOAD():
    CLIENT_IP = request.remote_addr
    UPLOADS = request.files.get('UPLOAD_FILE')
    
    if UPLOADS:
        FILENAME = secure_filename(UPLOADS.filename)
        TRANSFER_ID = f"{CLIENT_IP}_{FILENAME}"
        DESTINATION = os.path.join(Configuration.DOWNLOADS, FILENAME)
        
        UPLOADS.seek(0, os.SEEK_END)
        TOTAL_BYTES = UPLOADS.tell()
        UPLOADS.seek(0)
        
        TRANSFERRED_BYTES = 0
        
        with open(DESTINATION, 'wb') as OUTPUT:
            while True:
                IS_CANCELLED = False
                if hasattr(Configuration, 'CANCELLED_TRANSFERS'):
                    IS_CANCELLED = TRANSFER_ID in Configuration.CANCELLED_TRANSFERS
                elif getattr(Configuration, 'IS_CANCELLED', False):
                    IS_CANCELLED = True

                if IS_CANCELLED:
                    OUTPUT.close()
                    if os.path.exists(DESTINATION):
                        os.remove(DESTINATION)
                    SOCKETS.emit('FORCE_DISCONNECT')
                    return "Cancelled by Host", 400

                CHUNK = UPLOADS.stream.read(Configuration.BUFFER)
                if not CHUNK: break
                
                OUTPUT.write(CHUNK)
                TRANSFERRED_BYTES += len(CHUNK)
                
                Configuration.TASKS.put(('PROGRESS_BAR', TRANSFERRED_BYTES, TOTAL_BYTES, TRANSFER_ID))
        
        return "Transfer Success", 200
    
    return "Transfer Failed", 400

def STREAM(FILE_PATH, FILENAME, CLIENT_IP, TRANSFER_ID):
    TOTAL_BYTES = os.path.getsize(FILE_PATH)
    TRANSFERRED_BYTES = 0
    
    Configuration.TASKS.put(('START_TRANSFER', FILENAME, TOTAL_BYTES, CLIENT_IP, TRANSFER_ID))
    
    try:
        with open(FILE_PATH, 'rb') as OUTPUT:
            while True:
                IS_CANCELLED = False
                if hasattr(Configuration, 'CANCELLED_TRANSFERS'):
                    IS_CANCELLED = TRANSFER_ID in Configuration.CANCELLED_TRANSFERS
                elif getattr(Configuration, 'IS_CANCELLED', False):
                    IS_CANCELLED = True

                if IS_CANCELLED:
                    SOCKETS.emit('FORCE_DISCONNECT')
                    break 
                
                CHUNK = OUTPUT.read(Configuration.BUFFER)
                if not CHUNK: break
                
                TRANSFERRED_BYTES += len(CHUNK)
                Configuration.TASKS.put(('PROGRESS_BAR', TRANSFERRED_BYTES, TOTAL_BYTES, TRANSFER_ID))
                yield CHUNK
                
    except GeneratorExit:
        if TRANSFERRED_BYTES < TOTAL_BYTES:
            logging.warning(f"Transfer aborted by client (Discarded/Disconnected) for {FILENAME}")
            Configuration.TASKS.put(('TRANSFER_STOP', TRANSFER_ID))
        else:
            Configuration.TASKS.put(('PROGRESS_BAR', TOTAL_BYTES, TOTAL_BYTES, TRANSFER_ID))
            
    except Exception as e:
        logging.error(f"Error during transfer: {e}")
        Configuration.TASKS.put(('TRANSFER_STOP', TRANSFER_ID))

@API.route('/download_offer')
def ROUTE_DOWNLOAD_OFFER():
    CLIENT_IP = request.remote_addr
    
    if Configuration.ACTIVE_OFFER and os.path.exists(Configuration.ACTIVE_OFFER['FILE_PATH']):
        DESTINATION = Configuration.ACTIVE_OFFER['FILE_PATH']
        FILENAME = Configuration.ACTIVE_OFFER['FILE_NAME']
        
        TRANSFER_ID = f"{CLIENT_IP}_{FILENAME}"
        
        if hasattr(Configuration, 'CANCELLED_TRANSFERS') and TRANSFER_ID in Configuration.CANCELLED_TRANSFERS:
            Configuration.CANCELLED_TRANSFERS.remove(TRANSFER_ID)
        else:
            Configuration.IS_CANCELLED = False 
        
        return Response(STREAM(DESTINATION, FILENAME, CLIENT_IP, TRANSFER_ID), headers={
            'Content-Disposition': f'attachment; filename="{FILENAME}"',
            'Content-Type': 'application/octet-stream'
        })
        
    return "Not Found", 404

@API.route('/cancel_offer', methods=['POST'])
def ROUTE_CANCEL_OFFER():
    Configuration.ACTIVE_OFFER = None
    return "Declined", 200