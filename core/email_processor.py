from services.email_service import EmailService
from services.ai_service import AIService
from services.tryton_service import TrytonService
from models.email_message import EmailMessage, AIResponse

class EmailProcessor:
    def __init__(self):
        self.email_svc = EmailService()
        self.ai_svc = AIService()
        self.tryton_svc = TrytonService()

    def fetch_emails(self) -> list[EmailMessage]:
        return self.email_svc.fetch_unread_emails()

    def process_email(self, email: EmailMessage) -> AIResponse:
        customer = self.tryton_svc.get_customer_by_email(email.sender)

        response = self.ai_svc.analyze_and_draft(email, customer)

        return response

    def send_reply(self, to: str, subject: str, body: str) -> bool:
        return self.email_svc.send_email(to, subject, body)