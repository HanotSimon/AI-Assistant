import requests
from config.settings import settings

class TrytonService:
    def __init__(self):
        self.base_url = f"http://{settings.tryton_host}:{settings.tryton_port}/{settings.tryton_db}"
        self.headers = {
            "Authorization": f"Bearer {settings.tryton_api_key}",
            "Content-Type": "application/json"
        }

    def get_customer_by_email(self, email: str):
        try:
            url = f"{self.base_url}/measurement_control/party/{email}"

            r = requests.get(url, headers=self.headers)
            r.raise_for_status()

            data = r.json()

            if not data:
                return {"found": False}
            return {"found": True, "data": data}

        except Exception as e:
            return {"found": False, "error": str(e)}