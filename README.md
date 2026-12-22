# CommentSense

**Sentiment analysis for YouTube comments · Kathmandu University · COMP 311 · Fifth semester**

Compare how three recurrent networks interpret one English comment, or score a video's latest top-level comments and download a CSV. The single-comment workflow runs locally without a YouTube account, API key or database.

[Quick start](#quick-start) · [Train and evaluate](#train-and-evaluate) · [Deployment](docs/deployment.md) · [Data](data/README.md) · [Team](#team-and-project-history)

![CommentSense single-comment comparison interface](docs/comment-comparison.png)

## Quick start

Use Python 3.11 and Node.js 22 or 24. Run Python commands from the repository root. The commands below use a macOS or Linux shell. On Windows, activate the virtual environment with `.venv\Scripts\Activate.ps1` in PowerShell.

### 1. Train a small model set

```bash
git clone https://github.com/abiral-adhikari/CommentSense.git
cd CommentSense
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m training.train --per-class 100 --epochs 1
python -m unittest -v
```

This smoke test uses 300 examples to check the path from data to predictions. **Use a full training run for meaningful predictions.** No separate data download or Google Drive login is required.

### 2. Start Flask

```bash
python -m flask --app backend.app run --host 127.0.0.1 --port 5328
```

[Check the loaded model directories](http://127.0.0.1:5328/health). If the response is `503`, check that you trained from the project root or set `MODEL_DIR` to the parent of the model folders.

### 3. Start Next.js in a second terminal

```bash
cd CommentSense/frontend
npm ci
npm run dev
```

Open [Single comment](http://localhost:3000/predict) and try “I loved the soundtrack, but the ending felt rushed.” Each available classifier returns three scores and a label. Disagreement between models is useful when a comment contains mixed opinions.

For [YouTube analysis](http://localhost:3000), enable YouTube Data API v3 and export `YOUTUBE_API_KEY` in the **Flask terminal** before restarting Flask. Paste a watch URL, short link or Shorts URL. Choose a model and up to 100 recent top-level comments. The client displays 12 results per page. **Download CSV** exports the full returned batch. Replies and private videos are outside this workflow.

## Repository map

| Path | Purpose |
| --- | --- |
| [data/](data/README.md) | Compressed, cleaned Twitter corpus, class counts, source credit and rebuild instructions |
| [training/notebooks/](training/notebooks) | Original Colab work on collection, preprocessing, vectorization and model experiments |
| [training/prepare.py](training/prepare.py) | Build the portable corpus from the team or Kaggle CSV |
| [training/train.py](training/train.py) | Balance, split, train, evaluate and export models |
| [sentiment.py](sentiment.py) | Shared word normalization, vocabulary, padding and label order |
| `artifacts/` | Local model output, excluded from Git |
| [backend/](backend) | Flask inference, YouTube access, optional RoBERTa support and container build |
| [frontend/](frontend) | Next.js, TypeScript, Redux, result tables, CSV export and optional accounts |
| [test_pipeline.py](test_pipeline.py) | Input validation, saved-model inference and simulated YouTube pagination |

## Train and evaluate

```bash
# Train all three networks on the balanced corpus.
python -m training.train

# Or train one network into a separate directory.
python -m training.train --model LSTM --output artifacts/full
MODEL_DIR=artifacts/full python -m unittest -v
```

The training command reads [159,366 distinct examples](data/README.md), balances the classes to 34,894 examples each, and reserves 20% for testing. It splits validation data from the remaining pool and learns a vocabulary of up to 30,000 entries from the training fold. The label order is **negative, neutral, positive**. Seed 42 controls sampling and splitting. Hardware and library versions can still affect results.

Each network uses 128-dimensional embeddings, recurrent layers of 128 and 32 units, a 32-unit ReLU layer, dropout and a three-class softmax. Training uses Adam, sparse categorical cross-entropy and early stopping on validation loss. LSTM and GRU process text in both directions.

| Model | Sequence length | Dropout | Batch | Max epochs | Validation fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| LSTM | 50 | 0.70 | 256 | 20 | 20% |
| GRU | 50 | 0.50 | 256 | 20 | 20% |
| RNN | 100 | 0.32 | 128 | 30 | 10% |

Training writes one directory per model. Keep the three files together when copying a run.

```text
artifacts/
├── GRU/
├── LSTM/
│   ├── model.keras      architecture and learned weights
│   ├── tokenizer.json   vocabulary, length and ordered labels
│   └── metrics.json     input hash, split sizes, curves and test metrics
└── RNN/
```

The repository excludes trained weights and fitted vocabularies. These binary outputs can be large, depend on the exact run and must stay paired. To serve an existing run, point `MODEL_DIR` at its parent directory or mount it at `/models` in the [backend container](docs/deployment.md). Restart Flask after replacing any files.

## Results from the course report

The team compared three classifiers on 21,306 held-out examples. These are the results recorded in section 3.6 of the January 2024 report. The table gives class-level F1 and overall accuracy.

| Network | Negative F1 | Neutral F1 | Positive F1 | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| Bidirectional LSTM | 0.89 | 0.94 | 0.89 | **91%** |
| Bidirectional GRU | 0.88 | 0.92 | 0.89 | 90% |
| Simple RNN | 0.86 | 0.92 | 0.86 | 88% |

The [original notebooks](training/notebooks) record several versions of preprocessing and training. The file originally titled “Copy of GRU” contains SimpleRNN layers and is preserved as [recurrent-experiment.ipynb](training/notebooks/recurrent-experiment.ipynb). The runnable trainer implements the report’s bidirectional GRU. It also removes duplicate texts, fits vocabularies on training data only and uses the same tokenizer logic at inference time. These choices change the split and scores. Read `metrics.json` for each new run.

Training labels come from Twitter. Sarcasm, multilingual dialogue and YouTube-specific slang can produce misleading scores. Scores describe model confidence, and the reported accuracy applies to the original test set. Optional pretrained RoBERTa is a separate comparison model.

## Team and project history

**Comment Sense** was a third-year, first-semester Computer Engineering project in the Department of Computer Science and Engineering at Kathmandu University. The team submitted the COMP 311 report to Mr. Dhiraj Shrestha on 1 January 2024.

| Contributor | Project work |
| --- | --- |
| [Abiral Adhikari](https://github.com/abiral-adhikari) | Colab experiments, collection and tokenization, sentiment model development, Flask prediction and integration work |
| [Prashant Manandhar](https://github.com/Eemayas) | Next.js interface, Flask integration, YouTube analysis, model comparison and shared training experiments |
| [Samir Wagle](https://github.com/SamirWagle) | [GRU and LSTM inference, comment preprocessing and sign-out routing](https://github.com/abiral-adhikari/CommentSense/commit/7a3b7607ce6c54c67d9de709fcfa365a37bd3985), [branch integration](https://github.com/abiral-adhikari/CommentSense/commit/39e0c29c1725a696d1e9e2f1f00567844488679c) and [dependency cleanup](https://github.com/abiral-adhikari/CommentSense/commit/65c27b24a864645856bd56ff0364311c4ea994fd). Shared dataset preparation and evaluation in Colab. |

The history includes the September 2023 Colab work, the December integration branch and the [team application](https://github.com/Eemayas/CommentSense) through July 2025. Joint notebook work is credited above even when a shared file was committed by one member. The notebooks retain exploratory cells and historical Drive paths. Use the command-line trainer for a clean run.

[MIT license for the application](LICENSE) · [Dataset attribution and terms](data/README.md)
