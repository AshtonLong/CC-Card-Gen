#!/usr/bin/env python3
r"""Write review sheets for the stand-alone check: every card as the student sees it.

Usage: python review_sheet.py <cards_dir or file.json>... --out DIR [--per-part 300] [--seed 0]

A student meets one card at a time, in random order, with no slides and no other cards in
view. The card writers can't judge whether a card survives that, because they have the
lecture in front of them. So this script lays out each card's front and answer on their
own, shuffles them across lectures (so neighbouring cards give nothing away) and splits
them into parts of about --per-part entries. Each part goes to a reviewer who has not
seen the lecture; see references/review_brief.md.

Each entry looks like this:

    [ch03.json#12 c1]
    FRONT:  Agglomeration raises productivity through [...], matching and learning.
    ANSWER: sharing

The id is the cards file and the card's 0-based position in it. A cloze note gives one
entry per cloze number (c1, c2, ...); the blank is [...], or [hint] when the cloze has a
hint. A basic card gives one entry. "extra", the figure and the source are left out
because the student sees them only after answering.
"""
import argparse
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_cards import prompts_for  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", required=True, help="folder to write part1.txt, part2.txt, ... into")
    ap.add_argument("--per-part", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    files = []
    for p in args.paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, f) for f in os.listdir(p) if f.endswith(".json"))
        else:
            files.append(p)

    entries, notes = [], 0
    for path in files:
        name = os.path.basename(path)
        for i, c in enumerate(json.load(open(path, encoding="utf-8"))):
            if not isinstance(c, dict):
                continue
            notes += 1
            for label, front, answer in prompts_for(c):
                cid = f"{name}#{i}" + (f" {label}" if label else "")
                entries.append(f"[{cid}]\nFRONT:  {front.strip()}\nANSWER: {answer.strip()}\n")
    if not entries:
        sys.exit("no cards found")

    random.Random(args.seed).shuffle(entries)
    parts = max(1, math.ceil(len(entries) / max(1, args.per_part)))
    size = math.ceil(len(entries) / parts)
    os.makedirs(args.out, exist_ok=True)
    for old in os.listdir(args.out):                  # sheets from an earlier run are stale
        if old.startswith("part") and old.endswith(".txt"):
            os.remove(os.path.join(args.out, old))
    print(f"{len(entries)} card fronts from {notes} notes in {len(files)} files -> {parts} part(s)")
    for k in range(parts):
        chunk = entries[k * size:(k + 1) * size]
        path = os.path.join(args.out, f"part{k + 1}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(chunk))
        print(f"  {path}: {len(chunk)} entries")


if __name__ == "__main__":
    main()
