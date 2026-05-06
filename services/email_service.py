from email.utils import parseaddr
import imaplib
import smtplib
import email as email_lib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from config.settings import settings
from models.email_message import EmailMessage

class EmailService:

    def fetch_unread_emails(self) -> list[EmailMessage]:
        messages = []

        with imaplib.IMAP4_SSL(settings.imap_host, settings.imap_port) as imap:
            imap.login(settings.email_user, settings.email_pass)
            imap.select("INBOX")

            _, uids = imap.search(None, "UNSEEN")

            for uid in uids[0].split():

                _, data = imap.fetch(uid, "(BODY.PEEK[])")

                raw = data[0][1]
                msg = email_lib.message_from_bytes(raw)

                body = self._extract_body(msg)

                sender_raw = msg.get("From", "")
                sender_email = parseaddr(sender_raw)[1]

                messages.append(EmailMessage(
                    uid=uid.decode(),
                    sender=sender_email,
                    subject=self.decode_mime_header(msg.get("Subject", "")),
                    body=body,
                ))

        return messages

    def _extract_body(self, msg) -> str:
        """Extrait le texte d'un email en gérant tous les encodages."""
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    raw_bytes = part.get_payload(decode=True)
                    if raw_bytes:
                        charset = part.get_content_charset() or "utf-8"
                        try:
                            body = raw_bytes.decode(charset)
                        except (UnicodeDecodeError, LookupError):
                            body = raw_bytes.decode("latin-1")
                    break
        else:
            raw_bytes = msg.get_payload(decode=True)
            if raw_bytes:
                charset = msg.get_content_charset() or "utf-8"
                try:
                    body = raw_bytes.decode(charset)
                except (UnicodeDecodeError, LookupError):
                    body = raw_bytes.decode("latin-1")

        return body

    def send_email(self, to: str, subject: str, body: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg["From"] = settings.email_user
            msg["To"] = to
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain", "utf-8"))

            with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
                smtp.starttls()
                smtp.login(settings.email_user, settings.email_pass)
                smtp.sendmail(settings.email_user, to, msg.as_string())
            return True
        except Exception as e:
            print(f"Erreur envoi email : {e}")
            return False
    
    def decode_mime_header(self, value: str) -> str:
        decoded_parts = decode_header(value)
        result = ""

        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                result += part.decode(encoding or "utf-8", errors="ignore")
            else:
                result += part

        return result