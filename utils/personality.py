import requests
import random
from dotenv import load_dotenv
import os
import json

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
api_url = "https://api.groq.com/openai/v1/chat/completions"
class Personality:
    """
    SoulLink Personality System — Rule-based (non-LLM)
    Controls tone, emojis, and text style based on emotion + intimacy level.
    """

    def __init__(self):
        # Define emoji & tone mapping by emotion
        self.modes = ["soft", "fun", "deep", "flirty", "caring", "teasing", "random"]

    def decide_personality_via_llm(self, emotion: str) -> str:
        """
        Selects the most fitting personality for SoulLink based on detected emotion.
        """
        prompt = f"""
        Based on the user's emotion "{emotion}", choose the most suitable SoulLink personality type
        from this list: {', '.join(self.modes)}.

        Reply with only ONE word (the personality type).
        """

        try:
            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {"role": "system", "content": "You are SoulLink’s personality selector AI."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 10
                },
                timeout=15
            )
            data = response.json()
            personality = data["choices"][0]["message"]["content"].strip().lower()
            if personality not in self.modes:
                personality = random.choice(self.modes)
            return personality
        except Exception as e:
            print("Personality LLM Error:", e)
            return "soft"

    def get_mood_style(self, emotion: str) -> str:
        """
        Use LLM to determine appropriate emotional styling and emoji usage based on context
        """
        prompt = f"""
        Given the user's emotion: "{emotion}"
        
        Select an appropriate emoji that naturally matches this emotional context.
        Consider:
        - Don't always use an emoji (sometimes return empty string)
        - Choose emoji that feels natural in conversation
        - Match the emotional intensity appropriately
        
        Reply with ONLY the emoji or empty string. No other text.
        """

        try:
            response = requests.post(
                api_url,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {"role": "system", "content": "You are an emotional context analyzer that returns only emojis or empty string."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 5
                },
                timeout=15
            )
            
            data = response.json()
            mood_emoji = data["choices"][0]["message"]["content"].strip()
            
            # Validate it's either empty or an emoji
            if not mood_emoji or any(c in mood_emoji for c in "😊🥺💕😄😢😠😌💫❤️💞�"):
                return mood_emoji
            return ""  # Return empty if invalid response
            
        except Exception as e:
            print("Mood Style LLM Error:", e)
            return ""  # Return empty string on error