"""Parity report: the Python port against the Java jar's own output (aspect-extractor.md, "How we prove it matches").

    python -m pipeline.extract.parity data/base-project/raw_review_input_file.txt data/base-project/java_output.txt
        [--limit N] [--seed S] [--out docs/reports/extractor-parity.md]

The base project left the jar's input (43,539 punctuated reviews) and its output, one line each. The report gives the
share of lines whose pairs match exactly, pair precision and recall across all lines, and the 50 worst lines.
--limit picks a random sample of lines, because one full pass takes hours on a laptop CPU.
"""
import argparse
import random
import re
import time
from collections import Counter

PAIR = re.compile(r'\("([^"]*)","([^"]*)"\)')


def frontmatter(tags: str) -> str:
    """The repo's note frontmatter, so a regenerated report keeps it."""
    import datetime
    return f"---\ncreated: {datetime.date.today()}\ntype: audit\nstatus: complete\ntags: [{tags}]\n---\n\n"


def parse_jar_line(line: str):
    """The jar prints [("m","a"), ("m","a")] with unescaped quotes (quirk 7); a regex reads it safely."""
    return [(m.lower(), a.lower()) for m, a in PAIR.findall(line)]


def compare(expected, actual):
    """(matched pairs, expected count, actual count), counting duplicates as the jar emits them."""
    matched = sum((Counter(expected) & Counter(actual)).values())
    return matched, len(expected), len(actual)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("answers")
    p.add_argument("--limit", type=int)
    p.add_argument("--seed", type=int, default=2019)
    p.add_argument("--out", default="docs/reports/extractor-parity.md")
    args = p.parse_args(argv)

    with open(args.input, encoding="utf-8") as f:
        texts = f.read().splitlines()
    with open(args.answers, encoding="utf-8") as f:
        answers = f.read().splitlines()
    assert len(texts) == len(answers), (len(texts), len(answers))
    indexes = list(range(len(texts)))
    if args.limit and args.limit < len(indexes):
        indexes = sorted(random.Random(args.seed).sample(indexes, args.limit))

    from .extractor import AspectExtractor
    extractor = AspectExtractor()
    started = time.time()
    rows = []
    for start in range(0, len(indexes), 200):
        chunk = indexes[start:start + 200]
        for i, actual in zip(chunk, extractor.extract_many([texts[i] for i in chunk])):
            expected = parse_jar_line(answers[i])
            rows.append((i, expected, actual, *compare(expected, actual)))
        print(f"{len(rows)} of {len(indexes)} lines", flush=True)

    matched = sum(r[3] for r in rows)
    n_expected = sum(r[4] for r in rows)
    n_actual = sum(r[5] for r in rows)
    exact_order = sum(1 for r in rows if r[1] == r[2])
    exact_set = sum(1 for r in rows if Counter(r[1]) == Counter(r[2]))
    precision = matched / n_actual if n_actual else 1.0
    recall = matched / n_expected if n_expected else 1.0

    def misses(r):
        return (r[4] - r[3]) + (r[5] - r[3])

    worst = sorted(rows, key=lambda r: (-misses(r), r[0]))[:50]
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(frontmatter("absa, extractor, parity") + "# Extractor parity: Python port vs the Java jar\n\n")
        f.write(f"Lines compared: {len(rows)} of {len(texts)}"
                + (f" (random sample, seed {args.seed})" if len(rows) < len(texts) else "") + "\n")
        f.write(f"Run time: {time.time() - started:.0f} s\n\n")
        f.write("| Measure | Value |\n|---|---|\n")
        f.write(f"| Lines matching exactly, same order | {exact_order / len(rows):.1%} ({exact_order}) |\n")
        f.write(f"| Lines matching exactly, any order | {exact_set / len(rows):.1%} ({exact_set}) |\n")
        f.write(f"| Pair precision (port pairs the jar also gave) | {precision:.1%} ({matched} of {n_actual}) |\n")
        f.write(f"| Pair recall (jar pairs the port also gave) | {recall:.1%} ({matched} of {n_expected}) |\n\n")
        f.write("## The 50 worst lines\n\nMisses = jar pairs the port lacks + port pairs the jar lacks.\n\n")
        for i, expected, actual, m, ne, na in worst:
            f.write(f"### Line {i + 1} ({misses((i, expected, actual, m, ne, na))} misses)\n\n")
            f.write(f"Text: {texts[i]}\n\n")
            f.write(f"- jar only: {sorted((Counter(expected) - Counter(actual)).elements())}\n")
            f.write(f"- port only: {sorted((Counter(actual) - Counter(expected)).elements())}\n\n")
    print(f"exact {exact_order / len(rows):.1%}, precision {precision:.1%}, recall {recall:.1%} -> {args.out}")


if __name__ == "__main__":
    main()
