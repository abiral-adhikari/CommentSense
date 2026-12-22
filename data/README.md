# Twitter sentiment corpus

[The bundled gzip file](twitter.csv.gz) is a portable training table for the three recurrent networks. Training reads it directly. Each row has a `text` field and an integer `label`. Treat the posts as training examples. Their labels describe tweets and do not measure performance on YouTube.

| Label | Class | Retained examples |
| --- | --- | ---: |
| −1 | Negative | 34,894 |
| 0 | Neutral | 53,560 |
| 1 | Positive | 70,912 |
| | Total | 159,366 |

## Origin and changes

The project used `Twitter_Data.csv` with the column names `Comments` and `SentimentScore`. The shared copy had 162,980 records. Its SHA-256 digest is `03e9de69784fd795527633ad3387e0c6f9cd5b5dd86340f715e94d621aa4e728`.

Source credit goes to [Saurabh Shahane’s Twitter Sentiment Dataset on Kaggle](https://www.kaggle.com/datasets/saurabhshahane/twitter-sentiment-dataset), which acknowledges [Sherif Hussein, Twitter Sentiments Dataset, Mendeley Data V1 (2021)](https://doi.org/10.17632/z9zw7nt5h2.1). The Kaggle distribution uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain this attribution when redistributing the data.

[Preparation](../training/prepare.py) filters missing labels and empty text, removes handles, email addresses, links and digits, lowercases the English text, consolidates duplicates, and drops conflicting labels for identical normalized text. This is a derived dataset. It excludes raw YouTube downloads and private Drive files.

To rebuild the table from the class export, run these commands at the repository root. You can also supply the Kaggle version with `clean_text,category` headers. Nine records differed between the two copies checked. Use the bundled table for the same inputs.

```bash
mkdir -p data/raw
# Place Twitter_Data.csv in data/raw first.
python -m training.prepare data/raw/Twitter_Data.csv --output data/raw/rebuilt.csv.gz
python -c "import gzip; assert gzip.open('data/raw/rebuilt.csv.gz').read() == gzip.open('data/twitter.csv.gz').read()"
```

The trainer samples equally from the three classes, holds out 20% for testing, and builds the vocabulary only on the training portion. The random seed is 42. Each run records its input digest, split sizes, learning curves, confusion matrix and per-class metrics.
