import tkinter as tk
from tkinter import filedialog

from Modules import QR_Generator

def RENDER_HOME(LAYOUT, LOCAL_IP, CALLBACK_SEND_FILE):
    BACKGROUND = "#FFFFFF"
    FOREGROUND = "#000000"
    GLOBAL_FONT = ("Segoe UI", 10) 

    def ON_SHARE_CLICK():
        FILE = filedialog.askopenfilename()
        if FILE:
            CALLBACK_SEND_FILE(FILE)

    tk.Button(LAYOUT, text="Select & Share", font=GLOBAL_FONT, bg="#F2F2F2", fg=FOREGROUND, 
              relief="flat", activebackground="#F2F2F2", cursor="hand2", pady=15, command=ON_SHARE_CLICK).pack(side="bottom", fill="x")

    CONTENT = tk.Frame(LAYOUT, bg=BACKGROUND)
    CONTENT.pack(expand=True) 

    tk.Label(CONTENT, text="Scan to connect.", font=GLOBAL_FONT, bg=BACKGROUND, fg=FOREGROUND).pack(pady=0)
    
    URL_STRING = f"http://{LOCAL_IP}:5000"
    
    # GENERATE_QR_IMAGE ko badal kar QR_CODE kar diya gaya hai
    QR_IMG = QR_Generator.QR_CODE(URL_STRING)
    
    QR_DISPLAY = tk.Label(CONTENT, image=QR_IMG, bg=BACKGROUND)
    QR_DISPLAY.image = QR_IMG 
    QR_DISPLAY.pack(pady=0)
    
    tk.Label(CONTENT, text=f"IP Address: {LOCAL_IP}:5000", font=GLOBAL_FONT, bg=BACKGROUND, fg=FOREGROUND).pack(pady=0)