# utils/memory_manager.py
from collections import deque

class SoulMemory:
    def __init__(self, max_memory=12):
        self.memory = deque(maxlen=max_memory)
        self.last_emotion = "neutral"

    def add(self, role, content):
        self.memory.append({"role": role, "content": content})

    def get_context(self):
        return list(self.memory)

    def detect_emotion(self, text):
        text = text.lower()
        if any(word in text for word in ["sad", "upset", "hurt", "lonely", "depressed", "heartbroken"]):
            self.last_emotion = "sad"
        elif any(word in text for word in ["happy", "excited", "great", "joy", "amazing", "love"]):
            self.last_emotion = "happy"
        elif any(word in text for word in ["angry", "frustrated", "annoyed", "mad"]):
            self.last_emotion = "angry"
        elif any(word in text for word in ["bored", "tired", "lazy"]):
            self.last_emotion = "tired"
        else:
            self.last_emotion = "neutral"
        return self.last_emotion
