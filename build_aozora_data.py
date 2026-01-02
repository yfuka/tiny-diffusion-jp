#!/usr/bin/env python3
"""
Build data.txt from the globis-university/aozorabunko-clean dataset.
uv run build_aozora_data.py --author "夏目漱石" --modern-only
"""

from __future__ import annotations

import argparse
import sys

from datasets import load_dataset


def iter_texts(dataset, column: str):
    if column not in dataset.column_names:
        raise SystemExit(
            f"Column '{column}' not found. Available: {dataset.column_names}"
        )
    for row in dataset:
        text = row.get(column)
        if text:
            yield text


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build data.txt from aozorabunko-clean (Hugging Face)."
    )
    parser.add_argument(
        "--dataset",
        default="globis-university/aozorabunko-clean",
        help="Hugging Face dataset name",
    )
    parser.add_argument("--split", default="train", help="Dataset split to use")
    parser.add_argument(
        "--column",
        default="text",
        help="Text column name in the dataset",
    )
    parser.add_argument(
        "--author",
        default="",
        help="Filter by author name (substring match on combined surname+given name)",
    )
    parser.add_argument(
        "--author-family-key",
        default="姓",
        help="Meta key for author family name (surname)",
    )
    parser.add_argument(
        "--author-given-key",
        default="名",
        help="Meta key for author given name",
    )
    parser.add_argument(
        "--modern-only",
        action="store_true",
        help="Filter meta['文字遣い種別'] == '新字新仮名'",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=0,
        help="Optional max number of characters to write (0 = no limit)",
    )
    parser.add_argument(
        "--streaming",
        action="store_true",
        help="Use streaming mode (lower memory, requires network)",
    )
    parser.add_argument(
        "--output",
        default="data.txt",
        help="Output path",
    )
    args = parser.parse_args()

    dataset = load_dataset(args.dataset, split=args.split, streaming=args.streaming)

    total = 0
    max_chars = args.max_chars if args.max_chars > 0 else None
    with open(args.output, "w", encoding="utf-8") as f:
        for row in dataset:
            if args.modern_only:
                meta = row.get("meta") or {}
                if meta.get("文字遣い種別") != "新字新仮名":
                    continue
            if args.author:
                meta = row.get("meta") or {}
                family = str(meta.get(args.author_family_key, "")).strip()
                given = str(meta.get(args.author_given_key, "")).strip()
                if not family and not given:
                    continue
                combined = f"{family}{given}"
                combined_spaced = f"{family} {given}".strip()
                if args.author not in combined and args.author not in combined_spaced:
                    continue
            text = row.get(args.column)
            if not text:
                continue
            if max_chars is not None and total >= max_chars:
                break
            if max_chars is not None:
                remaining = max_chars - total
                if remaining <= 0:
                    break
                if len(text) > remaining:
                    text = text[:remaining]
            f.write(text)
            f.write("\n")
            total += len(text) + 1

    print(f"Wrote {total} characters to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
