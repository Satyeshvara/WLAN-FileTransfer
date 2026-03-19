import tkinter as tk
import webbrowser

def SHOW_DEVELOPER_OVERVIEW(PARENT_WINDOW):
    DIALOG = tk.Toplevel(PARENT_WINDOW)
    DIALOG.title("Developer's Overview")
    
    DIALOG.resizable(False, False)
    DIALOG.configure(bg="#FFFFFF")
    
    DIALOG.grab_set()
    DIALOG.focus_set()

    def OPEN_GITHUB():
        webbrowser.open("https://github.com/Satyeshvara/WLAN-FileTransfer")
        
    UPDATE = tk.Button(DIALOG, text="Check for Updates...", font=("Segoe UI", 10), 
              bg="#F2F2F2", fg="#000000", relief="flat", cursor="hand2", 
              pady=15, command=OPEN_GITHUB)
    UPDATE.pack(side="bottom", fill="x")

    CONTENT = tk.Frame(DIALOG, bg="#FFFFFF")
    CONTENT.pack(fill="both", padx=25, pady=25)

    tk.Label(CONTENT, text="Application: WLAN File Transfer", font=("Segoe UI", 10), 
             bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)
    
    tk.Label(CONTENT, text="Version: 1.0.0", font=("Segoe UI", 10), 
             bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)
    
    tk.Label(CONTENT, text="Designer & Developer: Satish Kumar Singh", font=("Segoe UI", 10), 
             bg="#FFFFFF", fg="#000000", anchor="w").pack(fill="x", pady=0)