import os
import tkinter as tk

import Configuration
from Modules.GUI_Home import RENDER_HOME
from Modules.Window_DevelopersOverview import SHOW_DEVELOPER_OVERVIEW

class APPLICATION_GUI:
    def __init__(self, MAIN, CORE):
        self.MAIN = MAIN
        self.CORE = CORE
        
        self.MAIN.title("WLAN File Transfer")
        self.MAIN.geometry("500x500")
        self.MAIN.resizable(False, False)
        self.MAIN.configure(bg="#FFFFFF")

        self.SETUP_MENU_BAR()
        self.SETUP_LAYOUT()

    def SETUP_MENU_BAR(self):
        MENU_FONT = ("Segoe UI", 10)
        
        self.MENU_BAR = tk.Menu(self.MAIN, bg="#FFFFFF", relief="flat", font=MENU_FONT)
        
        self.FILE_MENU = tk.Menu(self.MENU_BAR, tearoff=0, bg="#FFFFFF", relief="flat", activebackground="#F2F2F2", activeforeground="#000000", borderwidth=0, font=MENU_FONT)
        
        # Hardcoded folder name ki jagah Configuration variable use kiya gaya hai
        self.FILE_MENU.add_command(label="Open 'Downloads'", command=lambda: os.startfile(Configuration.DOWNLOADS))
        self.FILE_MENU.add_separator()
        self.FILE_MENU.add_command(label="Exit", command=self.MAIN.destroy)
        self.MENU_BAR.add_cascade(label="File", menu=self.FILE_MENU)
        
        self.MANUAL_MENU = tk.Menu(self.MENU_BAR, tearoff=0, bg="#FFFFFF", relief="flat", activebackground="#F2F2F2", activeforeground="#000000", borderwidth=0, font=MENU_FONT)
        self.MANUAL_MENU.add_command(label="Developer's Overview", command=self.SHOW_DEVELOPER_INFO)
        self.MENU_BAR.add_cascade(label="Manual", menu=self.MANUAL_MENU)
        
        self.MAIN.config(menu=self.MENU_BAR)

    def SHOW_DEVELOPER_INFO(self):
        SHOW_DEVELOPER_OVERVIEW(self.MAIN)

    def SETUP_LAYOUT(self):
        self.LAYOUT = tk.Frame(self.MAIN, bg="#FFFFFF")
        self.LAYOUT.pack(expand=True, fill="both")

    def INITIALIZE_VIEWS(self, LOCAL_IP, DOWNLOADS, CALLBACK_SEND_FILE):
        RENDER_HOME(self.LAYOUT, LOCAL_IP, CALLBACK_SEND_FILE)