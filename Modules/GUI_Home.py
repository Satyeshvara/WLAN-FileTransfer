import tkinter as tk
from tkinter import filedialog

from Modules import QR_Generator

def RENDER_HOME(PARENT_FRAME, LOCAL_IP, CALLBACK_SEND_FILE):
    WIN_BG = "#FFFFFF"
    WIN_TEXT_PRIMARY = "#000000"
    GLOBAL_FONT = ("Segoe UI", 10) 

    def ON_SHARE_CLICK():
        FILE_PATH = filedialog.askopenfilename()
        if FILE_PATH:
            CALLBACK_SEND_FILE(FILE_PATH)

    tk.Button(PARENT_FRAME, text="Select & Share", font=GLOBAL_FONT, bg="#F2F2F2", fg=WIN_TEXT_PRIMARY, 
              relief="flat", activebackground="#F2F2F2", cursor="hand2", pady=15, command=ON_SHARE_CLICK).pack(side="bottom", fill="x")

    CENTER_FRAME = tk.Frame(PARENT_FRAME, bg=WIN_BG)
    CENTER_FRAME.pack(expand=True) 

    tk.Label(CENTER_FRAME, text="Scan to connect.", font=GLOBAL_FONT, bg=WIN_BG, fg=WIN_TEXT_PRIMARY).pack(pady=0)
    
    URL_STRING = f"http://{LOCAL_IP}:5000"
    QR_IMG = QR_Generator.GENERATE_QR_IMAGE(URL_STRING)
    IMAGE_CONTAINER = tk.Label(CENTER_FRAME, image=QR_IMG, bg=WIN_BG)
    IMAGE_CONTAINER.image = QR_IMG 
    IMAGE_CONTAINER.pack(pady=0)
    
    tk.Label(CENTER_FRAME, text=f"IP Address: {LOCAL_IP}:5000", font=GLOBAL_FONT, bg=WIN_BG, fg=WIN_TEXT_PRIMARY).pack(pady=0)