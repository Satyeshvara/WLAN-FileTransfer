import os
import threading
import time
import tkinter as tk
from tkinter import messagebox

import Configuration
from Modules import Network
from Modules.GUI_Application import APPLICATION_GUI
# File aur class ka naya naam update kiya gaya hai
from Modules.Window_DownloadManager import DOWNLOAD_MANAGER_GUI
from Server import API, SOCKETS

class CORE:
    def __init__(self, MAIN):
        self.MAIN = MAIN
        self.ACTIVE_TRANSFERS = {} 
        
        self.GUI_VIEW = APPLICATION_GUI(self.MAIN, self)
        
        self.SETUP_UI()
        self.MAIN.after(100, self.SYNC)

    def SETUP_UI(self):
        LOCAL_IP = Network.LOCAL_IP()
        self.GUI_VIEW.INITIALIZE_VIEWS(LOCAL_IP, Configuration.DOWNLOADS, self.SHARE)

    def SHARE(self, FILE_PATH):
        FILENAME = os.path.basename(FILE_PATH)
        NEW_OFFER_ID = int(time.time())
        
        Configuration.ACTIVE_OFFER = {
            'OFFER_ID': NEW_OFFER_ID, 
            'FILE_NAME': FILENAME, 
            'FILE_PATH': FILE_PATH
        }
        
        with API.app_context():
            SOCKETS.emit('NEW_OFFER', {'FILE_NAME': FILENAME, 'OFFER_ID': NEW_OFFER_ID})

    def CANCEL_TRANSFER(self, TRANSFER_ID):
        if not hasattr(Configuration, 'CANCELLED_TRANSFERS'):
            Configuration.CANCELLED_TRANSFERS = set()
        Configuration.CANCELLED_TRANSFERS.add(TRANSFER_ID)
        
        if TRANSFER_ID in self.ACTIVE_TRANSFERS:
            del self.ACTIVE_TRANSFERS[TRANSFER_ID]

    def SYNC(self):
        while not Configuration.TASKS.empty():
            TASK = Configuration.TASKS.get_nowait()
            
            # 1. Receive/Upload Request Handling
            if TASK[0] == 'ASK_UPLOAD':
                FILENAME, FILE_SIZE, CLIENT_IP, TRANSFER_ID = TASK[1], TASK[2], TASK[3], TASK[4]
                
                if len(self.ACTIVE_TRANSFERS) >= 5:
                    Configuration.CONSENT = False
                    Configuration.TRIGGER.set()
                    continue

                SIZE_MB = round(int(FILE_SIZE) / (1024 * 1024), 2)
                
                # Title "Downloads" se "Download Manager" kar diya gaya hai
                USER_RESPONSE = messagebox.askyesno(
                    "Download Manager", 
                    f"Client Device: {CLIENT_IP}\n\nName: {FILENAME}\nSize: {SIZE_MB} MB\n\nDownload?"
                )
                
                Configuration.CONSENT = USER_RESPONSE
                
                if hasattr(Configuration, 'CANCELLED_TRANSFERS') and TRANSFER_ID in Configuration.CANCELLED_TRANSFERS:
                    Configuration.CANCELLED_TRANSFERS.remove(TRANSFER_ID)
                else:
                    Configuration.IS_CANCELLED = False  
                
                Configuration.TRIGGER.set() 
                
                if USER_RESPONSE:
                    # Naya class name aur SIZE_MB parameter pass kiya gaya hai
                    self.ACTIVE_TRANSFERS[TRANSFER_ID] = DOWNLOAD_MANAGER_GUI(
                        self.MAIN, 
                        FILENAME,
                        SIZE_MB,
                        CLIENT_IP,
                        TRANSFER_ID,
                        self.CANCEL_TRANSFER
                    )
                    self.ACTIVE_TRANSFERS[TRANSFER_ID].PROGRESS_BAR(0, int(FILE_SIZE))
            
            # 2. Send/Download Start Handling
            elif TASK[0] == 'START_TRANSFER':
                FILENAME, TOTAL_BYTES, CLIENT_IP, TRANSFER_ID = TASK[1], TASK[2], TASK[3], TASK[4]
                
                if hasattr(Configuration, 'CANCELLED_TRANSFERS') and TRANSFER_ID in Configuration.CANCELLED_TRANSFERS:
                    Configuration.CANCELLED_TRANSFERS.remove(TRANSFER_ID)
                else:
                    Configuration.IS_CANCELLED = False

                if len(self.ACTIVE_TRANSFERS) < 5:
                    # Size calculate karke window ko bhejenge
                    SIZE_MB = round(int(TOTAL_BYTES) / (1024 * 1024), 2)
                    self.ACTIVE_TRANSFERS[TRANSFER_ID] = DOWNLOAD_MANAGER_GUI(
                        self.MAIN, 
                        FILENAME,
                        SIZE_MB, 
                        CLIENT_IP,
                        TRANSFER_ID,
                        self.CANCEL_TRANSFER
                    )
                    self.ACTIVE_TRANSFERS[TRANSFER_ID].PROGRESS_BAR(0, TOTAL_BYTES)

            # 3. Progress Update Handling
            elif TASK[0] == 'PROGRESS_BAR':
                TRANSFERRED_BYTES, TOTAL_BYTES, TRANSFER_ID = TASK[1], TASK[2], TASK[3]
                
                if TRANSFER_ID in self.ACTIVE_TRANSFERS:
                    self.ACTIVE_TRANSFERS[TRANSFER_ID].PROGRESS_BAR(TRANSFERRED_BYTES, TOTAL_BYTES)
                    
                    if TRANSFERRED_BYTES >= TOTAL_BYTES:
                        del self.ACTIVE_TRANSFERS[TRANSFER_ID]

            # 4. Abort Transfer Handling
            elif TASK[0] == 'TRANSFER_STOP':
                TRANSFER_ID = TASK[1]
                if TRANSFER_ID in self.ACTIVE_TRANSFERS:
                    self.ACTIVE_TRANSFERS[TRANSFER_ID].TRANSFER_STOP()
                    del self.ACTIVE_TRANSFERS[TRANSFER_ID]
                
        self.MAIN.after(100, self.SYNC)

def START_BACKEND_SERVER():
    SOCKETS.run(API, host="0.0.0.0", port=5000, debug=False, use_reloader=False)

if __name__ == "__main__":
    BACKGROUND_SERVER_THREAD = threading.Thread(target=START_BACKEND_SERVER, daemon=True)
    BACKGROUND_SERVER_THREAD.start()

    MAIN = tk.Tk()
    CONTROLLER_INSTANCE = CORE(MAIN)
    MAIN.mainloop()