import qrcode
import os

def generate_qr(url: str, filepath: str):
    # Garante que o diretório existe
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # Gera o QR Code
    img = qrcode.make(url)
    img.save(filepath)

    return filepath
