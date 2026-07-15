import re
import numpy as np
from nltk.stem.porter import PorterStemmer

stemmer = PorterStemmer()


def tokenize(sentence: str) -> list[str]:
    sentence = re.sub(r"[^\w\s]", "", sentence.lower())
    return sentence.split()


def stem(word: str) -> str:
    return stemmer.stem(word.lower())


def bag_of_words(tokenized_sentence: list[str], all_words: list[str]) -> np.ndarray:
    stemmed = [stem(w) for w in tokenized_sentence]
    bag = np.zeros(len(all_words), dtype=np.float32)
    for idx, w in enumerate(all_words):
        if w in stemmed:
            bag[idx] = 1.0
    return bag