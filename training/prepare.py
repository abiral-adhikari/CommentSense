"""Build the portable training table from the class project or Kaggle export."""
import argparse
import csv
import gzip
import io
import re
from pathlib import Path


def prepare(source, output):
    with open(source, encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        columns = {"Comments": "SentimentScore", "clean_text": "category"}
        text, label = next(((t, y) for t, y in columns.items()
                            if {t, y} <= set(rows.fieldnames or [])), (None, None))
        if not text:
            raise ValueError("Expected Comments,SentimentScore or clean_text,category")
        examples = set()
        for row in rows:
            if row[label] not in ("-1", "0", "1") or not row[text]:
                continue
            # Remove links, handles, email addresses and numbers before distribution.
            cleaned = re.sub(r"(?i)\S*@\S+|(?:https?://|www\.)\S+|\d+", " ", row[text])
            cleaned = " ".join(re.findall(r"[a-z]+(?:'[a-z]+)?", cleaned.lower()))
            if cleaned:
                examples.add((cleaned, int(row[label])))
    # Drop conflicting duplicates before splitting so a text occurs in only one fold.
    labels = dict(examples)
    conflicts = {x for x, y in examples if labels[x] != y}
    with open(output, "wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
        with io.TextIOWrapper(gz, encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["text", "label"])
            writer.writerows(sorted((x, y) for x, y in labels.items() if x not in conflicts))
    print(f"Wrote {len(labels) - len(conflicts):,} distinct examples to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", default="data/twitter.csv.gz")
    args = parser.parse_args()
    prepare(args.source, args.output)
