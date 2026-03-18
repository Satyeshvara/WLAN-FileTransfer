import socket

def GET_LOCAL_IP():
    try:
        TEMP_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        TEMP_SOCKET.connect(("8.8.8.8", 80))
        LOCAL_IP = TEMP_SOCKET.getsockname()[0]
        TEMP_SOCKET.close()
        return LOCAL_IP
    except: 
        return "127.0.0.1"