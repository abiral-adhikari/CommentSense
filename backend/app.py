"""Inference service for the Next.js application. Start from the repository root."""
import json
import os
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from flask import Flask, request
from werkzeug.exceptions import HTTPException, BadGateway, BadRequest, ServiceUnavailable
import requests

from sentiment import LABELS, MODELS, encode, tokens

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16384
ROOT = Path(os.environ.get("MODEL_DIR", "artifacts"))


def available():
    names = [name for name in MODELS if all((ROOT / name / f).is_file()
             for f in ("model.keras", "tokenizer.json"))]
    if os.environ.get("ENABLE_ROBERTA") == "1":
        names.append("Roberta")
    return names


@lru_cache(maxsize=4)
def load(name):
    if name == "Roberta":
        from transformers import pipeline
        return pipeline("text-classification", model="cardiffnlp/twitter-roberta-base-sentiment",
                        framework="pt", device=-1, top_k=None)
    from tensorflow import keras
    folder = ROOT / name
    spec = json.loads((folder / "tokenizer.json").read_text())
    model = keras.models.load_model(folder / "model.keras", compile=False)
    if (spec["labels"] != list(LABELS) or model.input_shape[-1] != spec["length"]
            or model.output_shape[-1] != 3 or model.layers[0].input_dim != len(spec["vocab"]) + 2):
        raise ServiceUnavailable("Mismatched model and tokenizer. Mount the complete training output.")
    return model, spec


def result(scores):
    index = max(range(3), key=scores.__getitem__)
    return {"type": 2 * index, **{f"{label}_score": round(float(value) * 100, 2)
                                 for label, value in zip(LABELS, scores)}}


def predict(name, texts):
    if name not in available():
        raise ServiceUnavailable(f"{name} is unavailable. Check /health and the model directory.")
    if name == "Roberta":
        items = load(name)(texts, truncation=True, max_length=512, batch_size=8)
        return [result([r["score"] for r in sorted(row, key=lambda r: r["label"])]) for row in items]
    model, spec = load(name)
    x = encode(texts, spec["vocab"], spec["length"])
    return [result(row) for row in model(x, training=False).numpy()]


@app.errorhandler(HTTPException)
def problem(exc):
    return {"error": exc.description}, exc.code


@app.get("/health")
def health():
    names = available()
    return {"models": names, "youtube": bool(os.getenv("YOUTUBE_API_KEY"))}, 200 if names else 503


@app.route("/single-comment-analysis", methods=["GET", "POST"])
def single():
    data = request.get_json() if request.method == "POST" else request.args
    text = data.get("text") if isinstance(data, dict) else None
    if not isinstance(text, str) or len(text) > 2000 or not tokens(text):
        raise BadRequest("Enter English text of up to 2,000 characters.")
    names = available()
    if not names:
        raise ServiceUnavailable("Train a model or mount the artifacts directory first.")
    return {"comment": text, **{name: predict(name, [text])[0] for name in names}}


def video_id(url):
    try:
        parsed = urlparse(url)
        host = parsed.hostname
    except ValueError:
        raise BadRequest("Invalid YouTube link.")
    if parsed.scheme in {"https", "http"}:
        if host == "youtu.be":
            video = parsed.path.strip("/")
        elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
            video = (parsed.path.split("/")[2] if parsed.path.startswith("/shorts/")
                     else parse_qs(parsed.query).get("v", [""])[0])
        else:
            video = ""
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            return video
    raise BadRequest("Provide a YouTube video URL.")


def fetch_comments(video, count):
    key = os.getenv("YOUTUBE_API_KEY")
    if not key:
        raise ServiceUnavailable("Set YOUTUBE_API_KEY on the Flask server to read YouTube comments.")
    try:
        response = requests.get("https://www.googleapis.com/youtube/v3/commentThreads",
                                params={"part": "snippet", "videoId": video, "maxResults": count,
                                        "textFormat": "plainText", "order": "time"},
                                headers={"X-Goog-Api-Key": key}, timeout=15)
        response.raise_for_status()
        texts = [item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                 for item in response.json()["items"]]
    except (requests.RequestException, KeyError, ValueError, TypeError):
        raise BadGateway("Unable to read comments. Check the video, API key and quota.") from None
    return [text for text in texts if isinstance(text, str) and tokens(text)]


@app.get("/get_comments_analysis")
@app.get("/get_comments_analysis_pagination")
def youtube():
    args = request.args
    video = video_id(args.get("youtubeLink") or args.get("youtube_link", ""))
    model = args.get("model", "LSTM")
    if model not in (*MODELS, "Roberta"):
        raise BadRequest("Unknown model.")
    try:
        count = int(args.get("comment", "100").removesuffix(" comments"))
        page = int(args.get("page_number", "1"))
    except ValueError:
        raise BadRequest("Invalid comment count or page.")
    if not 1 <= count <= 100 or page < 1 or page > (count + 11) // 12:
        raise BadRequest("Request 1–100 comments and a valid page.")
    if model not in available():
        raise ServiceUnavailable("Train or enable the selected model first.")
    texts = fetch_comments(video, count)
    if not texts:
        raise BadRequest("This video returned no usable comments.")
    subset = texts if args.get("all") == "1" else texts[(page - 1) * 12:page * 12]
    scores = predict(model, subset) if subset else []
    return {"videoId": video, "total": len(texts),
            "comments": [dict(comment=text, **row) for text, row in zip(subset, scores)]}
