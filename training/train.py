"""Train the three COMP 311 classifiers and export self-contained artifact directories."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from tensorflow import keras

from sentiment import LABELS, MODELS, encode, vocabulary

SEED = 42


def examples(path, per_class):
    groups = [[], [], []]
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["label"] not in ("-1", "0", "1"):
                raise ValueError("Expected labels -1, 0 and 1")
            groups[int(row["label"]) + 1].append(row["text"])
    limit = min(map(len, groups))
    if per_class is not None:
        limit = min(limit, per_class)
    if limit < 15:
        raise ValueError("Provide at least 15 examples per class")
    rng = np.random.default_rng(SEED)
    texts = [x for group in groups for x in rng.choice(group, limit, replace=False)]
    labels = np.repeat(np.arange(3), limit)
    return train_test_split(texts, labels, test_size=.2, random_state=SEED, stratify=labels)


def classifier(name, size, length):
    layers = keras.layers
    cell = {"LSTM": layers.LSTM, "GRU": layers.GRU, "RNN": layers.SimpleRNN}[name]
    dropout = {"LSTM": .7, "GRU": .5, "RNN": .32}[name]
    first = cell(128, return_sequences=True)
    last = cell(32, kernel_constraint=keras.constraints.max_norm(3))
    if name != "RNN":
        first, last = layers.Bidirectional(first), layers.Bidirectional(last)
    model = keras.Sequential([
        keras.Input(shape=(length,), dtype="int32"),
        layers.Embedding(size, 128, mask_zero=True),
        layers.Dropout(dropout), first, last,
        layers.Dense(32, activation="relu", kernel_regularizer=keras.regularizers.l2(.0001)),
        layers.Dropout(dropout), layers.Dense(3, activation="softmax"),
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def train(args, name, split):
    keras.backend.clear_session()
    keras.utils.set_random_seed(SEED)
    pool, test, y_pool, y_test = split
    train, val, y_train, y_val = train_test_split(
        pool, y_pool, test_size=.1 if name == "RNN" else .2, random_state=SEED, stratify=y_pool)
    vocab = vocabulary(train)
    length = 100 if name == "RNN" else 50
    model = classifier(name, len(vocab) + 2, length)
    batch = 128 if name == "RNN" else 256
    history = model.fit(
        encode(train, vocab, length), y_train,
        validation_data=(encode(val, vocab, length), y_val),
        epochs=args.epochs or (30 if name == "RNN" else 20), batch_size=batch,
        callbacks=[keras.callbacks.EarlyStopping(patience=1, restore_best_weights=True)],
        verbose=2,
    )
    predictions = model.predict(encode(test, vocab, length), batch_size=batch, verbose=0).argmax(1)
    metrics = classification_report(y_test, predictions, target_names=LABELS,
                                    output_dict=True, zero_division=0)
    metrics.update(confusion_matrix=confusion_matrix(y_test, predictions).tolist(),
                   history=history.history, seed=SEED, train=len(train), validation=len(val),
                   test=len(test), data_sha256=hashlib.sha256(args.data.read_bytes()).hexdigest())
    dest = args.output / name
    dest.mkdir(parents=True, exist_ok=True)
    model.save(dest / "model.keras")
    (dest / "tokenizer.json").write_text(json.dumps(dict(vocab=vocab, length=length, labels=LABELS)))
    (dest / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(f"{name} saved to {dest} with holdout accuracy {metrics['accuracy']:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/twitter.csv.gz"))
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    parser.add_argument("--model", choices=(*MODELS, "all"), default="all")
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--per-class", type=int, help="Limit balanced examples per class for a smoke test")
    args = parser.parse_args()
    if args.epochs is not None and args.epochs < 1:
        parser.error("--epochs must be positive")
    split = examples(args.data, args.per_class)
    for name in MODELS if args.model == "all" else [args.model]:
        train(args, name, split)
