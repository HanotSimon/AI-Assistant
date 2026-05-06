from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QListWidget, QTextEdit, QPushButton, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from core.email_processor import EmailProcessor
from models.email_message import EmailMessage

class FetchThread(QThread):
    """Récupère les emails en arrière-plan."""
    emails_fetched = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, processor: EmailProcessor):
        super().__init__()
        self.processor = processor

    def run(self):
        try:
            emails = self.processor.fetch_emails()
            self.emails_fetched.emit(emails)
        except Exception as e:
            self.error.emit(str(e))


class ProcessThread(QThread):
    """Appelle l'IA en arrière-plan"""
    response_ready = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, processor: EmailProcessor, email: EmailMessage):
        super().__init__()
        self.processor = processor
        self.email = email

    def run(self):
        try:
            response = self.processor.process_email(self.email)
            self.response_ready.emit(response)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.processor = EmailProcessor()
        self.emails: list[EmailMessage] = []
        self.current_email = None

        self.setWindowTitle("Assistant Email IA")
        self.resize(1100, 700)
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        # Panneau gauche
        left = QVBoxLayout()
        self.btn_fetch = QPushButton("Récupérer les emails")
        self.btn_fetch.clicked.connect(self.fetch_emails)
        self.email_list = QListWidget()
        self.email_list.currentRowChanged.connect(self.on_email_selected)
        left.addWidget(self.btn_fetch)
        left.addWidget(QLabel("Emails reçus :"))
        left.addWidget(self.email_list)

        # Panneau droit
        right = QVBoxLayout()
        self.lbl_sender = QLabel("Sélectionnez un email")
        self.email_body = QTextEdit()
        self.email_body.setReadOnly(True)
        self.email_body.setMaximumHeight(200)

        self.btn_generate = QPushButton("Générer une réponse IA")
        self.btn_generate.clicked.connect(self.generate_reply)

        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("color: gray; font-style: italic;")

        self.reply_editor = QTextEdit()
        self.reply_editor.setPlaceholderText("La réponse générée apparaîtra ici...")

        self.btn_send = QPushButton("Envoyer la réponse")
        self.btn_send.clicked.connect(self.send_reply)
        self.btn_send.setEnabled(False)

        right.addWidget(self.lbl_sender)
        right.addWidget(self.email_body)
        right.addWidget(self.btn_generate)
        right.addWidget(self.lbl_status)
        right.addWidget(QLabel("Réponse (modifiable avant envoi) :"))
        right.addWidget(self.reply_editor)
        right.addWidget(self.btn_send)

        layout.addLayout(left, 1)
        layout.addLayout(right, 2)

    def fetch_emails(self):
        self.btn_fetch.setEnabled(False)
        self.btn_fetch.setText("Chargement...")
        self.fetch_thread = FetchThread(self.processor)
        self.fetch_thread.emails_fetched.connect(self.on_emails_loaded)
        self.fetch_thread.error.connect(lambda e: QMessageBox.critical(self, "Erreur", e))
        self.fetch_thread.start()

    def on_emails_loaded(self, emails):
        self.emails = emails
        self.email_list.clear()
        for e in emails:
            self.email_list.addItem(f"{e.sender} — {e.subject}")
        self.btn_fetch.setEnabled(True)
        self.btn_fetch.setText("Récupérer les emails")

    def on_email_selected(self, row):
        if row < 0:
            return
        self.current_email = self.emails[row]
        self.lbl_sender.setText(f"De : {self.current_email.sender}")
        self.email_body.setPlainText(self.current_email.body)
        self.btn_send.setEnabled(False)
        self.reply_editor.clear()
        self.lbl_status.setText("")

    def generate_reply(self):
        if not self.current_email:
            return

        # Désactive les boutons pendant la génération
        self.btn_generate.setEnabled(False)
        self.btn_generate.setText("Génération en cours...")
        self.btn_send.setEnabled(False)
        self.lbl_status.setText("L'IA réfléchit, patientez...")

        # Lance l'ia dans un thread séparé
        self.process_thread = ProcessThread(self.processor, self.current_email)
        self.process_thread.response_ready.connect(self.on_response_ready)
        self.process_thread.error.connect(self.on_generation_error)
        self.process_thread.start()

    def on_response_ready(self, response):
        """Appelé quand l'IA a fini — dans le thread UI, pas de risque."""
        self.reply_editor.setPlainText(response.draft)
        self.btn_send.setEnabled(True)
        self.btn_generate.setEnabled(True)
        self.btn_generate.setText("Générer une réponse IA")
        self.lbl_status.setText("Réponse générée — vérifiez avant d'envoyer.")

    def on_generation_error(self, error_msg):
        self.btn_generate.setEnabled(True)
        self.btn_generate.setText("Générer une réponse IA")
        self.lbl_status.setText("Erreur lors de la génération.")
        QMessageBox.critical(self, "Erreur IA", error_msg)
        print(f"Erreur IA : {error_msg}")

    def send_reply(self):
        if not self.current_email:
            return
        body = self.reply_editor.toPlainText()
        subject = f"Re: {self.current_email.subject}"
        ok = self.processor.send_reply(self.current_email.sender, subject, body)
        if ok:
            self.lbl_status.setText("Email envoyé.")
            QMessageBox.information(self, "Envoi", "Email envoyé avec succès !")
        else:
            QMessageBox.critical(self, "Erreur", "Échec de l'envoi.")