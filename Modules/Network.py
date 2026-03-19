import socket

def LOCAL_IP():
    try:
        PROBE = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        PROBE.connect(("8.8.8.8", 80))
        LOCAL_IP = PROBE.getsockname()[0]
        PROBE.close()
        return LOCAL_IP
    except: 
        return "127.0.0.1"