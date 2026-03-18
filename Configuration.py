import os
import platform
import queue
import threading

GUI_QUEUE = queue.Queue()
UPLOAD_EVENT = threading.Event()
UPLOAD_DECISION = False
CURRENT_OFFER = None
SAVE_DIR = "Downloads"

os.makedirs(SAVE_DIR, exist_ok=True)

def GET_DYNAMIC_CHUNK_SIZE():
    SYSTEM_OS = platform.system()
    
    if SYSTEM_OS == "Windows":
        return 8 * 1024 * 1024
    elif SYSTEM_OS == "Linux" or SYSTEM_OS == "Darwin":
        return 4 * 1024 * 1024
        
    return 1024 * 1024

OPTIMAL_CHUNK_SIZE = GET_DYNAMIC_CHUNK_SIZE()