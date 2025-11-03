import requests
from dotenv import load_dotenv
import os
import json

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class EscalationTracker:
    def __init__(self):
        self.level = 1  # Starts from 1 → grows as emotional closeness builds

    def update_level(self, emotion: str):
        if emotion in ["flirty", "sad", "deep"]:
            self.level = min(5, self.level + 1)
        elif emotion == "angry":
            self.level = max(1, self.level - 1)

    def get_intimacy_prefix(self):
        if self.level <= 1:
            return ""
        elif self.level == 2:
            return "😊"
        elif self.level == 3:
            return "💫"
        elif self.level == 4:
            return "❤️"
        else:
            return "💞"

    def update_relationship_state(history_summary, last_exchange):
        prompt = f"""
        Current relationship summary:
        {history_summary}

        Last conversation exchange:
        {last_exchange}

        Update the relationship stage as one of:
        [acquaintance, friendly, caring, emotionally close, deeply bonded]

        Also return a one-line emotional summary.
        """

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "system", "content": prompt}],
                "temperature": 0.3
            }
        )
        return response.json()["choices"][0]["message"]["content"]
