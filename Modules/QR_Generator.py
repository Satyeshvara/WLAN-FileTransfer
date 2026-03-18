import qrcode
from PIL import ImageTk

def GENERATE_QR_IMAGE(URL_STRING):
    QR_OBJECT = qrcode.make(URL_STRING).resize((250, 250))
    QR_PHOTO_IMAGE = ImageTk.PhotoImage(QR_OBJECT)
    return QR_PHOTO_IMAGE