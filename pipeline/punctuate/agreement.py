"""Soft check for s02 (build-plan A4): how often the local model puts the same mark after the same word as
3162's punctuated text did. A report, not a test: 3162 used the 2019 hosted demo, not this file.

    python -m pipeline.punctuate.agreement data/raw/Hotel_Reviews_Sample.csv <raw_review_input_file.txt> [--out FILE]

Reviews are matched to 3162 lines by their words alone (lowercase, punctuation removed).
"""
import argparse
import csv
import re

from ..stages.s01_fit_dataset import EMPTY_HALVES
from ..stages.s02_clean_reviews import repair_apostrophes
from .model import Punctuator

MARKS = ",.?!:;-"


def words_and_marks(text):
    """['great', 'location'], ['', '.'] for "Great location." (the mark after each word, '' for none)."""
    words, marks = [], []
    for token in text.split():
        core = token.rstrip(MARKS)
        if not core:
            if marks:
                marks[-1] = token[0]
            continue
        words.append(re.sub(r"[^\w']", "", core.lower()))
        marks.append(token[len(core)] if len(core) < len(token) else "")
    return words, marks


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("sample")
    p.add_argument("reference")
    p.add_argument("--out", default="punctuation-agreement.md")
    args = p.parse_args(argv)

    reference = {}
    with open(args.reference, encoding="utf-8") as f:
        for line in f:
            words, marks = words_and_marks(line)
            reference.setdefault(tuple(words), marks)

    with open(args.sample, encoding="utf-8", newline="") as f:
        halves = [r[c].strip() for r in csv.DictReader(f) if r.get("Hotel_Name")
                  for c in ("Positive_Review", "Negative_Review") if r[c].strip() not in EMPTY_HALVES]
    texts = list(dict.fromkeys(repair_apostrophes(h) for h in halves))
    ours = Punctuator().punctuate_many(texts)

    matched = slots = same = exact = 0
    confusion = {}
    for text in ours:
        words, marks = words_and_marks(text)
        theirs = reference.get(tuple(words))
        if theirs is None:
            continue
        matched += 1
        exact += marks == theirs
        for a, b in zip(marks, theirs):
            slots += 1
            same += a == b
            confusion[(b or "none", a or "none")] = confusion.get((b or "none", a or "none"), 0) + 1

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("# Punctuation agreement: local model vs 3162's text\n\n")
        f.write(f"Distinct sample reviews: {len(texts)}. Matched to a 3162 line by their words: {matched}.\n\n")
        f.write("| Measure | Value |\n|---|---|\n")
        f.write(f"| Word slots with the same mark (or both none) | {same / slots:.1%} ({same} of {slots}) |\n")
        f.write(f"| Reviews punctuated identically | {exact / matched:.1%} ({exact} of {matched}) |\n\n")
        f.write("## Most common disagreements (3162 mark -> local mark)\n\n| 3162 | local | count |\n|---|---|---|\n")
        for (b, a), n in sorted(((k, v) for k, v in confusion.items() if k[0] != k[1]), key=lambda kv: -kv[1])[:10]:
            f.write(f"| {b} | {a} | {n} |\n")
    print(f"matched {matched}, slot agreement {same / slots:.1%}, identical {exact / matched:.1%} -> {args.out}")


if __name__ == "__main__":
    main()
