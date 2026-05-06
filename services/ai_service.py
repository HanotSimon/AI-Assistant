# services/ai_service.py

from openai import OpenAI
import requests
from config.settings import settings
from models.email_message import EmailMessage, AIResponse

class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.ai_api_key)

    def analyze_and_draft(self, email: EmailMessage, customer_info: dict) -> AIResponse:

        prompt = f"""
        Tu es un assistant de support client professionnel lié à un système ERP.

        TON OBJECTIF :
        1. Vérifier si les informations client sont présentes dans les données fournies.
        2. Si OUI : afficher clairement toutes les informations client en début de réponse.
        3. Si NON ou si found = False : répondre exactement :
        "Vous n'êtes pas dans notre base de données !"

        RÈGLES STRICTES :
        - Ne jamais inventer d'informations.
        - Utilise uniquement les données fournies.
        - Si une valeur est None ou manquante, écris "Non disponible".
        - Réponse en français professionnel, claire et structurée.
        - Ne pas mentionner "JSON", "dict" ou "API".

        DONNÉES CLIENT :
        {customer_info}

        EMAIL REÇU :
        De : {email.sender}
        Objet : {email.subject}
        Message :
        {email.body}

        FORMAT DE RÉPONSE SI CLIENT EXISTE :

        Commence toujours par :

        INFORMATIONS CLIENT :
        - Nom :
        - Email :
        - Téléphone :
        - Adresse :

        Puis seulement ensuite la réponse au client.

        Ensuite :

        RÉPONSE :
        (texte professionnel, court et clair)
        """

        response = self.client.responses.create(
            model=settings.ai_model,
            
            input=[
                {
                    "role": "system",
                    "content": "Tu es un assistant email professionnel."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        draft = response.output_text
        return AIResponse(draft=draft, confidence=0.85)