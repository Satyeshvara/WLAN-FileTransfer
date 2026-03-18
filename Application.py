import os
import threading
import time
import tkinter as tk
from tkinter import messagebox

import Configuration
from Modules import Network
from Modules.GUI_Application import GUI_APPLICATION_MASTER
from Server import FLASK_APP, SOCKET_SERVER

class APP_CONTROLLER:
    def __init__(self, ROOT_WINDOW):
        self.ROOT_WINDOW = ROOT_WINDOW
        
        self.GUI_VIEW = GUI_APPLICATION_MASTER(self.ROOT_WINDOW, self)
        
        self.INITIALIZE_ALL_VIEWS()
        self.ROOT_WINDOW.after(100, self.PROCESS_GLOBAL_QUEUE)

    def INITIALIZE_ALL_VIEWS(self):
        LOCAL_IP = Network.GET_LOCAL_IP()
        self.GUI_VIEW.INITIALIZE_VIEWS(LOCAL_IP, Configuration.SAVE_DIR, self.HANDLE_FILE_SHARE)

    def HANDLE_FILE_SHARE(self, FILE_PATH):
        FILE_NAME = os.path.basename(FILE_PATH)
        NEW_OFFER_ID = int(time.time())
        
        Configuration.CURRENT_OFFER = {
            'OFFER_ID': NEW_OFFER_ID, 
            'FILE_NAME': FILE_NAME, 
            'FILE_PATH': FILE_PATH
        }
        
        with FLASK_APP.app_context():
            SOCKET_SERVER.emit('NEW_OFFER', {'FILE_NAME': FILE_NAME, 'OFFER_ID': NEW_OFFER_ID})

    def PROCESS_GLOBAL_QUEUE(self):
        while not Configuration.GUI_QUEUE.empty():
            MESSAGE_DATA = Configuration.GUI_QUEUE.get_nowait()
            
            if MESSAGE_DATA[0] == 'ASK_UPLOAD':
                FILE_NAME, FILE_SIZE = MESSAGE_DATA[1], MESSAGE_DATA[2]
                SIZE_MB = round(int(FILE_SIZE) / (1024 * 1024), 2)
                
                USER_RESPONSE = messagebox.askyesno(
                    "Incoming Transfer", 
                    f"Incoming file offer:\n\nName: {FILE_NAME}\nSize: {SIZE_MB} MB\n\nAccept transfer?"
                )
                
                Configuration.UPLOAD_DECISION = USER_RESPONSE
                Configuration.UPLOAD_EVENT.set() 
                
        self.ROOT_WINDOW.after(100, self.PROCESS_GLOBAL_QUEUE)

def START_BACKEND_SERVER():
    SOCKET_SERVER.run(FLASK_APP, host="0.0.0.0", port=5000, debug=False, use_reloader=False)

if __name__ == "__main__":
    BACKGROUND_SERVER_THREAD = threading.Thread(target=START_BACKEND_SERVER, daemon=True)
    BACKGROUND_SERVER_THREAD.start()

    MAIN_ROOT_WINDOW = tk.Tk()
    CONTROLLER_INSTANCE = APP_CONTROLLER(MAIN_ROOT_WINDOW)
    MAIN_ROOT_WINDOW.mainloop()