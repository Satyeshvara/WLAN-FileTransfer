import os
import time
import tkinter as tk
from tkinter import ttk

import Configuration

class DOWNLOAD_MANAGER_GUI:
    def __init__(self, PARENT_WINDOW, FILENAME, SIZE_MB, CLIENT_IP, TRANSFER_ID, CANCEL_CALLBACK):
        self.DIALOG = tk.Toplevel(PARENT_WINDOW)
        self.DIALOG.title("Download Manager")
        self.DIALOG.geometry("420x300")
        self.DIALOG.resizable(False, False)
        self.DIALOG.configure(bg="#FFFFFF")
        
        self.DIALOG.protocol("WM_DELETE_WINDOW", self.ON_CLOSE)
        
        self.TRANSFER_ID = TRANSFER_ID 
        self.CANCEL_CALLBACK = CANCEL_CALLBACK
        self.START_TIME = time.time()
        self.IS_CANCELLED = False
        self.IS_COMPLETED = False 

        # UI Styling Definitions - Sab kuch Normal font aur Black color mein
        NORMAL_FONT = ("Segoe UI", 10)
        BG_COLOR = "#FFFFFF"
        FG_COLOR = "#000000"

        # Bottom Cancel Button
        self.CANCEL = tk.Button(self.DIALOG, text="Cancel", font=NORMAL_FONT, 
                                bg="#F2F2F2", fg=FG_COLOR, relief="flat", cursor="hand2", 
                                pady=15, command=self.ON_CANCEL)
        self.CANCEL.pack(side="bottom", fill="x")

        # Main content area inside Top-Level Window
        CONTENT = tk.Frame(self.DIALOG, bg=BG_COLOR)
        CONTENT.pack(fill="both", expand=True, padx=25)

        # Layout setup using Grid
        CONTENT.columnconfigure(0, weight=0, pad=10) 
        CONTENT.columnconfigure(1, weight=1)         

        ROW = 0

        # Row 0: Client Device
        tk.Label(CONTENT, text="Client Device:", font=NORMAL_FONT, 
                 bg=BG_COLOR, fg=FG_COLOR, anchor="w").grid(row=ROW, column=0, sticky="w", pady=(20, 0))
        self.DEVICE_LBL = tk.Label(CONTENT, text=CLIENT_IP, font=NORMAL_FONT, 
                                  bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.DEVICE_LBL.grid(row=ROW, column=1, sticky="w", pady=(20, 0))

        ROW += 1
        # Row 1: File Name
        tk.Label(CONTENT, text="File:", font=NORMAL_FONT, 
                 bg=BG_COLOR, fg=FG_COLOR, anchor="w").grid(row=ROW, column=0, sticky="nw", pady=(5, 0))
        self.FILE = tk.Label(CONTENT, text=FILENAME, font=NORMAL_FONT, 
                             bg=BG_COLOR, fg=FG_COLOR, anchor="w", justify="left", wraplength=270)
        self.FILE.grid(row=ROW, column=1, sticky="w", pady=(5, 0))

        ROW += 1
        # Row 2: File Size
        tk.Label(CONTENT, text="Size:", font=NORMAL_FONT, 
                 bg=BG_COLOR, fg=FG_COLOR, anchor="w").grid(row=ROW, column=0, sticky="w", pady=(5, 0))
        self.SIZE_LBL = tk.Label(CONTENT, text=f"{SIZE_MB} MB", font=NORMAL_FONT, 
                             bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.SIZE_LBL.grid(row=ROW, column=1, sticky="w", pady=(5, 0))

        ROW += 1
        # Row 3: Speed / Status (Dynamic Prefix)
        # Prefix ko ek alag variable mein store kiya hai taaki ise dynamically change kar sakein
        self.STATUS_PREFIX_LBL = tk.Label(CONTENT, text="Speed:", font=NORMAL_FONT, 
                 bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.STATUS_PREFIX_LBL.grid(row=ROW, column=0, sticky="w", pady=(5, 10))
        
        self.SPEED_STATUS_VAL = tk.Label(CONTENT, text="Calculating...", font=NORMAL_FONT, 
                              bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.SPEED_STATUS_VAL.grid(row=ROW, column=1, sticky="w", pady=(5, 10))

        ROW += 1
        # Row 4: Progress Bar and Percentage (Spanning both columns)
        PROGRESS_FRAME = tk.Frame(CONTENT, bg=BG_COLOR)
        PROGRESS_FRAME.grid(row=ROW, column=0, columnspan=2, sticky="ew")

        STYLE = ttk.Style()
        STYLE.theme_use('default')
        STYLE.configure("Green.Horizontal.TProgressbar", background="#1DBF6E", thickness=15)
        
        self.INDICATOR = ttk.Progressbar(PROGRESS_FRAME, orient="horizontal", mode="determinate", style="Green.Horizontal.TProgressbar")
        self.INDICATOR.pack(fill="x", pady=5)

        self.PERCENTAGE = tk.Label(PROGRESS_FRAME, text="0%", font=NORMAL_FONT, 
                                   bg=BG_COLOR, fg=FG_COLOR, anchor="w")
        self.PERCENTAGE.pack(fill="x", pady=(5, 20))

    def PROGRESS_BAR(self, TRANSFERRED_BYTES, TOTAL_BYTES):
        if self.IS_CANCELLED or TOTAL_BYTES == 0 or self.IS_COMPLETED:
            return

        CURRENT_PERCENT = (TRANSFERRED_BYTES / TOTAL_BYTES) * 100
        
        self.INDICATOR['value'] = CURRENT_PERCENT
        self.PERCENTAGE.config(text=f"{int(CURRENT_PERCENT)}%")

        ELAPSED_TIME = time.time() - self.START_TIME
        if ELAPSED_TIME > 0:
            SPEED_BPS = TRANSFERRED_BYTES / ELAPSED_TIME
            SPEED_MBPS = SPEED_BPS / (1024 * 1024)
            # Yahan prefix "Speed:" set hoga
            self.STATUS_PREFIX_LBL.config(text="Speed:")
            self.SPEED_STATUS_VAL.config(text=f"{SPEED_MBPS:.2f} MB/s")

        self.DIALOG.update_idletasks()

        if CURRENT_PERCENT >= 100:
            self.TRANSFER_DONE()

    def TRANSFER_DONE(self):
        self.IS_COMPLETED = True
        # Complete hone par prefix "Status:" ho jayega
        self.STATUS_PREFIX_LBL.config(text="Status:")
        self.SPEED_STATUS_VAL.config(text="Done.", fg="#000000")
        
        def OPEN_FOLDER():
            os.startfile(Configuration.DOWNLOADS)

        # Sirf isi ka color Blue rahega
        self.CANCEL.config(state="normal", text="Open 'Downloads'", fg="#0170BF", command=OPEN_FOLDER) 

    def TRANSFER_STOP(self):
        if not self.IS_COMPLETED:
            self.IS_CANCELLED = True
            # Error aane par prefix "Status:" ho jayega aur text red nahi, balki black hi rahega
            self.STATUS_PREFIX_LBL.config(text="Status:")
            self.SPEED_STATUS_VAL.config(text="Something went wrong.", fg="#D93636")
            self.CANCEL.config(text="Close", fg="#000000", command=self.DIALOG.destroy)

    def ON_CANCEL(self):
        if not self.IS_COMPLETED:
            self.IS_CANCELLED = True
            if self.CANCEL_CALLBACK:
                self.CANCEL_CALLBACK(self.TRANSFER_ID) 
        self.DIALOG.destroy()

    def ON_CLOSE(self):
        self.ON_CANCEL()