import json
import os
import requests

CONFIG_FILE = "sms_config.json"


class SMSService:
    """
    Service d'envoi SMS via TextBee (textbee.dev).

    TextBee utilise votre téléphone Android comme passerelle SMS.
    Inscription gratuite sur https://textbee.dev
    Installez l'app TextBee sur votre Android pour obtenir votre Device ID.
    """

    API_URL = "https://api.textbee.dev/api/v1/gateway/devices/{device_id}/send-sms"

    def __init__(self):
        self.config = self._load_config()

    def _load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"api_key": "", "device_id": ""}

    def save_config(self, cfg: dict):
        self.config = cfg
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)

    def is_configured(self) -> bool:
        return bool(self.config.get("api_key")) and bool(self.config.get("device_id"))

    def send(self, to_number: str, message: str) -> tuple[bool, str]:

        if not self.is_configured():
            return False, "Service SMS non configuré"

        url = self.API_URL.format(device_id=self.config["device_id"])

        payload = {
            "recipients": [to_number],
            "message": message
        }

        headers = {
            "x-api-key": self.config["api_key"],
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=15)

            if response.status_code in [200, 201]:
                data = response.json()
                msg_id = data.get("data", {}).get("smsBatchId", "ok")
                return True, f"SMS envoyé ✔️ ID: {msg_id}"
            else:
                return False, f"Erreur HTTP {response.status_code} : {response.text}"

        except Exception as e:
            return False, f"Erreur : {str(e)}"