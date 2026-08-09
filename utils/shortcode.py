"""
Utility for generating random short codes and ensuring uniqueness.
"""

import string
import secrets
from sqlalchemy.orm import Session
import models

ALPHABET = string.ascii_letters + string.digits

def generate_short_code(length: int = 6) -> str:
    """
    Generate a random short code of given length.
    """
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))

def generate_unique_code(db: Session, length: int = 6) -> str:
    """
    Generate a random short code and verify it does not exist in the database.
    Retries until a unique code is found.
    """
    while True:
        code = generate_short_code(length)
        existing = db.query(models.URL).filter(models.URL.short_code == code).first()
        if not existing:
            return code
