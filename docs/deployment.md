# Deploy CommentSense

Train outside the web process. Keep a directory per training run and deploy the complete directory as a read-only mount. Run these commands from the repository root.

## Serve trained models

```bash
source .venv/bin/activate
python -m training.train --output artifacts/release
export MODEL_DIR="$PWD/artifacts/release"
python -m unittest -v
gunicorn --bind 127.0.0.1:5328 --workers 1 --timeout 180 backend.app:app
```

Flask discovers `LSTM`, `GRU` and `RNN` directories containing `model.keras` and `tokenizer.json`. A single model is sufficient. Each worker loads models on first use and keeps its own copy in memory. Mount only artifacts from a trusted training run. Replace a whole directory and restart the worker to switch releases.

### Container option

```bash
docker build -f backend/Dockerfile -t commentsense-api .
docker run --rm -p 127.0.0.1:5328:5328 \
  -v "$PWD/artifacts/release:/models:ro" \
  -e YOUTUBE_API_KEY commentsense-api
```

The image contains the inference code. The dataset, notebooks, application secrets and weights stay outside it. The non-root process must be able to read the mounted files. For a quick test after the README smoke run, mount `$PWD/artifacts` instead.

## Connect the web client

```bash
cd frontend
npm ci
cp .env.example .env.local
# Replace the empty NEXTAUTH_SECRET in .env.local with the output of this command.
openssl rand -hex 32
npm run typecheck
npm run build
npm start
```

Set `NEXTAUTH_URL` to the site's origin. Configure `FLASK_URL` before building if the API is not on `http://127.0.0.1:5328`. In separate containers use a private service address reachable from the Next.js server. Browser requests go to `/api/flask/*` on the same origin. Keep Flask private and use HTTPS, rate limits and quota controls for any public deployment.

| Variable | Where to set it | Purpose |
| --- | --- | --- |
| `MODEL_DIR` | Flask | Directory containing the model folders. Defaults to `artifacts`. |
| `YOUTUBE_API_KEY` | Flask only | Optional [YouTube Data API v3](https://developers.google.com/youtube/v3/docs/commentThreads/list) key. Single-comment scoring works without it. |
| `ENABLE_ROBERTA` | Flask | Optional pretrained comparison. See below. |
| `FLASK_URL` | Next.js at build time | Upstream for the same-origin rewrite. |
| `NEXTAUTH_URL`, `NEXTAUTH_SECRET` | Next.js | Site origin and a random per-deployment secret. |
| `NEXT_PUBLIC_ACCOUNTS` | Next.js at build time | Set to `1` to display the original sign-in navigation. |
| `MONGODB_URI` | Next.js | Required for stored profiles and password accounts. |
| `GITHUB_ID`, `GITHUB_SECRET`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Next.js | Optional OAuth credentials for configured providers. Register callbacks under `/api/auth/callback/github` and `/api/auth/callback/google`. |

The optional account screens are separate from sentiment analysis. Authentication routes require their own configuration. Do not commit `.env.local`, model weights or API keys.

## Test the API

```bash
curl -fsS http://127.0.0.1:5328/health
curl -fsS http://localhost:3000/api/flask/single-comment-analysis \
  -H 'Content-Type: application/json' -d '{"text":"I loved the soundtrack"}'
```

Health reports configured model folders and whether a YouTube key is set. It returns HTTP 503 when no model is configured. The POST request exercises actual loading and inference. The result includes the original comment and one object per model. Each object has `negative_score`, `neutral_score` and `positive_score` in percent. The UI expects `type` values 0, 2 and 4 respectively.

For video analysis, send `youtubeLink`, `model` and `comment` (1–100) to `GET /get_comments_analysis`. Pass `all=1` to score a complete batch for client pagination or use `page_number` for 12 at a time. The compatibility route `/get_comments_analysis_pagination` also requires the URL and model so users never share a global comment list.

## Optional RoBERTa

Install `python -m pip install -r backend/roberta.txt` in the local inference environment and set `ENABLE_ROBERTA=1` before startup. The first request downloads [Cardiff NLP’s Twitter RoBERTa sentiment model](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment). Allow additional RAM, disk space and startup time. The default container includes only the recurrent models.
