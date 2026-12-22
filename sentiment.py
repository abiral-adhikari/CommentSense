"""Shared vocabulary, class order and sequence conventions for training and inference."""
import re
from collections import Counter
import numpy as np

LABELS = ("negative", "neutral", "positive")
MODELS = ("LSTM", "GRU", "RNN")


def tokens(text):
    text = re.sub(r"<[^>]*>|[^\s]*@[^\s]+|(?:https?://|www\.)\S+", " ", text.lower())
    text = text.replace("’", "'").replace("won't", "will not").replace("can't", "can not")
    text = text.replace("n't", " not")
    return re.findall("[a-z]+", text)


def vocabulary(texts, size=30000):
    counts = Counter(word for text in texts for word in tokens(text))
    return {word: i for i, (word, _) in enumerate(counts.most_common(size - 2), 2)}


def encode(texts, vocab, length):
    # 0 is padding, 1 is an unseen token.
    sequences = np.zeros((len(texts), length), dtype=np.int32)
    for row, text in enumerate(texts):
        words = tokens(text)[:length]
        sequences[row, :len(words)] = [vocab.get(word, 1) for word in words]
    return sequences
