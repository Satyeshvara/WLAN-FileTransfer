import os
import tkinter as tk
import webbrowser

from Modules.GUI_Home import RENDER_HOME

class GUI_APPLICATION_MASTER:
    def __init__(self, ROOT_WINDOW, APP_CONTROLLER):
        self.ROOT_WINDOW = ROOT_WINDOW
        self.APP_CONTROLLER = APP_CONTROLLER
        
        self.ROOT_WINDOW.title("WLAN File Transfer")
        self.ROOT_WINDOW.geometry("500x500")
        self.ROOT_WINDOW.resizable(False, False)
        self.ROOT_WINDOW.configure(bg="#FFFFFF")

        self.SETUP_MENU_BAR()
        self.SETUP_MAIN_CONTAINER()

    def SETUP_MENU_BAR(self):
        MENU_FONT = ("Segoe UI", 10)
        
        self.MENU_BAR = tk.Menu(self.ROOT_WINDOW, bg="#FFFFFF", relief="flat", font=MENU_FONT)
        
        self.FILE_MENU = tk.Menu(self.MENU_BAR, tearoff=0, bg="#FFFFFF", relief="flat", activebackground="#F2F2F2", activeforeground="#000000", borderwidth=0, font=MENU_FONT)
        self.FILE_MENU.add_command(label="Open 'Downloads'", command=lambda: os.startfile("Downloads"))
        self.FILE_MENU.add_separator()
        self.FILE_MENU.add_command(label="Exit", command=self.ROOT_WINDOW.destroy)
        self.MENU_BAR.add_cascade(label="File", menu=self.FILE_MENU)
        
        self.MANUAL_MENU = tk.Menu(self.MENU_BAR, tearoff=0, bg="#FFFFFF", relief="flat", activebackground="#F2F2F2", activeforeground="#000000", borderwidth=0, font=MENU_FONT)
        self.MANUAL_MENU.add_command(label="Developer's Overview", command=self.SHOW_DEVELOPER_INFO)
        self.MENU_BAR.add_cascade(label="Manual", menu=self.MANUAL_MENU)
        
        self.ROOT_WINDOW.config(menu=self.MENU_BAR)

    def SHOW_DEVELOPER_INFO(self):
        DEV_WINDOW = tk.Toplevel(self.ROOT_WINDOW)
        DEV_WINDOW.title("Developer's Overview")
        
        DEV_WINDOW.resizable(False, False)
        DEV_WINDOW.configure(bg="#FFFFFF")
        
        DEV_WINDOW.grab_set()
        DEV_WINDOW.focus_set()

        def OPEN_GITHUB():
            webbrowser.open("https://github.com/Satyeshvara/WLAN-FileTransfer")
            
        tk.Button(DEV_WINDOW, text="Check for Updates...", font=("Segoe UI", 10), bg="#F2F2F2", fg="#000000", relief="flat", cursor="hand2", pady=15, command=OPEN_GITHUB).pack(side="bottom", fill="x")

        CONTENT_FRAME = tk.Frame(DEV_WINDOW, bg="#FFFFFF")
        CONTENT_FRAME.pack(fill="both", padx=25, pady=25)

        tk.Label(CONTENT_FRAME, text="Application: WLAN File Transfer", font=("Segoe UI", 10), bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)
        tk.Label(CONTENT_FRAME, text="Version: 1.0.0", font=("Segoe UI", 10), bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)
        tk.Label(CONTENT_FRAME, text="Designer & Developer: Satish Kumar Singh", font=("Segoe UI", 10), bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)

    def SETUP_MAIN_CONTAINER(self):
        self.MAIN_CONTAINER = tk.Frame(self.ROOT_WINDOW, bg="#FFFFFF")
        self.MAIN_CONTAINER.pack(expand=True, fill="both")

    def INITIALIZE_VIEWS(self, LOCAL_IP, DOWNLOADS_DIR, CALLBACK_SEND_FILE):
        RENDER_HOME(self.MAIN_CONTAINER, LOCAL_IP, CALLBACK_SEND_FILE)