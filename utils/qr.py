"""
Utility for generating QR codes for URLs.
"""

import qrcode
from io import BytesIO

def generate_qr(url: str) -> BytesIO:
    """
    Generate a QR code image for a given URL and return it as a BytesIO stream.
    The styling matches our application's dark theme.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="#667eea", back_color="#0f0f23")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return buffer
