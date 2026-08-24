import json
import os
import numpy as np

from app.chatbot.nlp_utils import tokenize, stem, bag_of_words
from app.chatbot.model import NeuralNet

BASE_DIR = os.path.dirname(__file__)
INTENTS_PATH = os.path.join(BASE_DIR, "data", "intents.json")
WEIGHTS_PATH = os.path.join(BASE_DIR, "data", "chatbot_weights.json")

IGNORE = {"?", "!", ".", ","}


def build_dataset():
    with open(INTENTS_PATH, "r", encoding="utf-8") as f:
        intents = json.load(f)["intents"]

    all_words = []
    tags = []
    xy = []

    for intent in intents:
        tag = intent["tag"]
        tags.append(tag)
        for pattern in intent["patterns"]:
            tokens = tokenize(pattern)
            all_words.extend(tokens)
            xy.append((tokens, tag))

    all_words = sorted(set(stem(w) for w in all_words if w not in IGNORE))
    tags = sorted(set(tags))

    X_train = []
    y_train = []
    for tokens, tag in xy:
        X_train.append(bag_of_words(tokens, all_words))
        y_train.append(tags.index(tag))


    return np.array(X_train, dtype=np.float32), np.array(y_train), all_words, tags, intents


def one_hot(y, num_classes):
    out = np.zeros((len(y), num_classes), dtype=np.float32)
    out[np.arange(len(y)), y] = 1.0
    return out


def train():
    X_train, y_train, all_words, tags, intents = build_dataset()

    input_size = len(all_words)
    hidden_size = 16
    num_classes = len(tags)
    y_onehot = one_hot(y_train, num_classes)

    net = NeuralNet(input_size, hidden_size, num_classes)

    epochs = 1000
    lr = 0.1
    for epoch in range(epochs):
        output = net.forward(X_train)
        net.backward(X_train, y_onehot, output, lr)
        if (epoch + 1) % 200 == 0:
            loss = -np.mean(np.sum(y_onehot * np.log(output + 1e-9), axis=1))
            print(f"epoch {epoch + 1}/{epochs}  loss={loss:.4f}")

    payload = {
        "model": net.to_dict(),
        "input_size": input_size,
        "hidden_size": hidden_size,
        "num_classes": num_classes,
        "all_words": all_words,
        "tags": tags,
        "responses": {i["tag"]: i["responses"] for i in intents},
    }

    with open(WEIGHTS_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f)

    print(f"Saved trained weights to {WEIGHTS_PATH}")


if __name__ == "__main__":
    train()