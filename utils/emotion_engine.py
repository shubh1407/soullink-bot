import random
import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
api_url = "https://api.groq.com/openai/v1/chat/completions"

class EmotionEngine:
    def __init__(self):
        self.emotions = ["neutral", "happy", "sad", "flirty", "angry", "curious"]
        self.last_emotion = "neutral"
    
    def detect_emotion(self, user_message: str) -> str:
        text = user_message.lower()
        if any(word in text for word in ["miss", "love", "cute", "babe", "dear"]):
            return "flirty"
        elif any(word in text for word in ["sad", "alone", "hurt", "cry", "lost"]):
            return "sad"
        elif any(word in text for word in ["angry", "hate", "mad", "annoyed"]):
            return "angry"
        elif any(word in text for word in ["wow", "great", "awesome", "happy", "fun"]):
            return "happy"
        elif "?" in text:
            return "curious"
        return random.choice(self.emotions)
    
    def detect_emotion_via_llm(self, text: str) -> str:
        """
        Detects emotion using Groq Llama model.
        """
        prompt = f"""
        You are an expert emotion detector for a loving girlfriend AI.
        Analyze the *emotion and tone* of the message below.
        You must consider emojis, tone, punctuation, and implied feelings.

        Message: "{text}"

        Return ONLY a JSON object like this:
        {{
        "emotion": "<one word from ['happy','sad','angry','romantic','teasing','caring','tired','neutral']>",
        "reason": "<short reason why>"
        }}

        Guidelines:
        - If message includes smiling, laughter, joy, emojis like 🙂😊😁😄 — use "happy"
        - If it sounds warm, affectionate, or intimate — use "romantic"
        - If it’s teasing or playful — use "teasing"
        - If it shows care, empathy, or love — use "caring"
        - If it’s sad, lonely, or negative — use "sad"
        - If it’s irritated or annoyed — use "angry"
        - If it’s calm, tired, or low energy — use "tired"
        - Only use "neutral" if it’s a plain statement with no clear emotion.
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
                        {"role": "system", "content": "You are an expert emotion recognizer."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 10
                },
                timeout=15
            )
            data = response.json()
            emotion = data["choices"][0]["message"]["content"].strip().lower()
            valid = [
                "happy", "sad", "angry", "stressed", "excited", "calm",
                "romantic", "flirty", "tired", "bored", "confused", "neutral"
            ]
            if emotion not in valid:
                emotion = "neutral"
            return emotion
        except Exception as e:
            print("EmotionEngine Error:", e)
            return "neutral"