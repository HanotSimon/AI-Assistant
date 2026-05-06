import os
from dataclasses import dataclass

@dataclass
class Settings:
    # Email IMAP (lecture)
    imap_host: str = os.getenv("IMAP_HOST", "imap.gmail.com")
    imap_port: int = int(os.getenv("IMAP_PORT", "993"))
    email_user: str = os.getenv("EMAIL_USER", "")
    email_pass: str = os.getenv("EMAIL_PASS", "")

    # Email SMTP (envoi)
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))

    # IA
    ai_model: str = os.getenv("AI_MODEL", "")
    ai_api_key: str = os.getenv("AI_API_KEY", "")

    # Tryton
    tryton_host: str = os.getenv("TRYTON_HOST", "localhost")
    tryton_port: int = int(os.getenv("TRYTON_PORT", "8069"))
    tryton_db: str = os.getenv("TRYTON_DB", "mydb")
    tryton_api_key: str = os.getenv("TRYTON_API_KEY", "")

settings = Settings()