import json
import os
import random
import numpy as np

from app.chatbot.nlp_utils import tokenize, bag_of_words
from app.chatbot.model import NeuralNet

BASE_DIR = os.path.dirname(__file__)
WEIGHTS_PATH = os.path.join(BASE_DIR, "data", "chatbot_weights.json")

CONFIDENCE_THRESHOLD = 0.65


class ChatbotService:
    def __init__(self):
        with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
            payload = json.load(f)

        self.all_words = payload["all_words"]
        self.tags = payload["tags"]
        self.responses = payload["responses"]
        self.net = NeuralNet.from_dict(
            payload["model"],
            payload["input_size"],
            payload["hidden_size"],
            payload["num_classes"],
        )

    def get_response(self, message: str) -> dict:
        tokens = tokenize(message)
        bow = bag_of_words(tokens, self.all_words).reshape(1, -1)
        probs = self.net.predict_proba(bow)[0]

        idx = int(np.argmax(probs))
        confidence = float(probs[idx])
        tag = self.tags[idx]

        if confidence < CONFIDENCE_THRESHOLD:
            tag = "fallback"

        reply = random.choice(self.responses.get(tag, self.responses["fallback"]))
        return {"reply": reply, "tag": tag, "confidence": confidence}


# Loaded once at import time — reused across requests, no per-request retrain/reload
chatbot_service = ChatbotService()