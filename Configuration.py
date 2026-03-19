import os
import platform
import queue
import threading

# --- GLOBAL APPLICATION STATE ---
TASKS = queue.Queue()
TRIGGER = threading.Event()

# Transfer Flags
CONSENT = False
ACTIVE_OFFER = None
IS_CANCELLED = False  # Fallback (Single transfer fail-safe ke liye)
CANCELLED_TRANSFERS = set()  # Naya logic: Multi-transfer IDs ko track karne ke liye

# Directory Setup
DOWNLOADS = "Downloads"
os.makedirs(DOWNLOADS, exist_ok=True)

# --- SYSTEM CONFIGURATION ---
def CALCULATE_CHUNK():
    PLATFORM = platform.system()
    
    # OS ke hisaab se optimal chunk size set karein (speed optimization ke liye)
    if PLATFORM == "Windows":
        return 8 * 1024 * 1024  # 8 MB
    elif PLATFORM in ["Linux", "Darwin"]:
        return 4 * 1024 * 1024  # 4 MB
        
    return 1024 * 1024  # 1 MB fallback

BUFFER = CALCULATE_CHUNK()