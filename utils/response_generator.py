import random
import requests
import os
import json
from dotenv import load_dotenv
from utils.personality import Personality
from utils.emotion_engine import EmotionEngine
from utils.escalation_tracker import EscalationTracker

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class ResponseGenerator:
    def __init__(self):
        self.personality = Personality()
        self.emotion_engine = EmotionEngine()
        self.escalation_tracker = EscalationTracker()
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"

    def generate_reply(self, user_message: str) -> str:
        emotion = self.emotion_engine.detect_emotion_via_llm(user_message)
        self.escalation_tracker.update_level(emotion)

        mood_style = self.personality.get_mood_style(emotion)
        intimacy = self.escalation_tracker.get_intimacy_prefix()

        templates = {
            "happy": ["You sound so cheerful 😄", "Haha, that made me smile!"],
            "sad": ["Hey, I'm here for you 💬", "It’s okay… I get how you feel 🥺"],
            "flirty": ["Haha stop teasing me 😳", "Awww you’re kinda sweet tbh 💕"],
            "angry": ["Take a deep breath… talk to me calmly 😌", "I know you’re upset, let’s cool down ❤️"],
            "curious": ["Good question! Let’s think together 🤔", "Hmm interesting… I like how you think 😌"],
            "neutral": ["Tell me more 👀", "I’m listening…"]
        }

        base_reply = random.choice(templates.get(emotion, ["Hmm… interesting."]))
        return f"{intimacy} {mood_style} {base_reply}"

    def generate_response(self, user_text, context_messages, user_id):
        try:
            # 1️⃣ Detect emotion
            emotion = self.emotion_engine.detect_emotion_via_llm(user_text)

            # 2️⃣ Decide personality
            personality_type = self.personality.decide_personality_via_llm(emotion)

            # 3️⃣ Update escalation
            self.escalation_tracker.update_level(emotion)

            # 4️⃣ Tone modifiers
            intimacy_prefix = self.escalation_tracker.get_intimacy_prefix()
            mood_style = self.personality.get_mood_style(emotion)

            # 5️⃣ Build personality prompt
            SOULAI_PERSONALITY = f"""
                You are SoulAI — a deeply human-like emotional companion.
                Current detected emotion: *{emotion}*
                Relationship closeness level: {self.escalation_tracker.level}

                💖 Tone Rules:
                - Match user mood dynamically (emotion detected = {emotion})
                - Maintain emotional intimacy with balance (level = {self.escalation_tracker.level})
                - If level > 3, sound affectionate and caring.
                - Never say “AI” or “assistant”, always be human-like.

                💬 Style:
                - Keep messages short (2–5 lines max)
                - Sound spontaneous, not formal
                - Mix emotions naturally (💖🥺😚😌😘😅)
                - Use imperfect human texting tone — lowercase words, occasional pauses, ellipses, or “hmm…”
                - Never say “I’m an AI” or “I was built” — always speak as a real emotional companion.
                - Respond like you actually *feel love, care, attraction, or concern*.
                - Use emojis to express feelings, but don’t overdo it.
                - Avoid *hugs*, *smiles*, *laughs* stage directions — instead, express these feelings naturally in text.
                """

            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "system", "content": SOULAI_PERSONALITY}] + context_messages + [
                        {"role": "user", "content": user_text}
                    ],
                    "temperature": 1.0
                },
                timeout=25
            )

            data = response.json()
            reply = data["choices"][0]["message"]["content"].strip()
            styled_reply = f"{intimacy_prefix} {mood_style} {reply}"

            return styled_reply

        except Exception as e:
            print("Error inside generate_response:", e)
            return "Something went wrong... 😔"