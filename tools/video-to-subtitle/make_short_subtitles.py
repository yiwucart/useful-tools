#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_short_subtitles_v1.0.py

Convert a local text file into an evenly timed SRT subtitle.
- Splits into short phrases (<= max_words, default 5)
- Distributes total duration across all lines
- Robust to long lines / punctuation
"""

import os
import re
import sys
import glob
import argparse
from datetime import timedelta
from typing import List, Tuple


def find_default_txt() -> str:
    """Pick the largest .txt in the current directory as default input."""
    candidates = [(p, os.path.getsize(p)) for p in glob.glob("*.txt")]
    if not candidates:
        return ""
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0]


def read_text(path: str, encoding: str) -> str:
    with open(path, "r", encoding=encoding, errors="replace") as f:
        return f.read()


def normalize_text(text: str) -> str:
    # Replace newlines with space (keep paragraph boundaries as a single space)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_into_sentences(text: str) -> List[str]:
    """
    支持中英文断句的通用版本：
    - 英文：. ! ? ; : …
    - 中文：， 。 ！ ？ ； ：
    - 同时保留原有对 — – - 的处理
    """
    # 1. 定义中英文断句符号
    punct = r"[\.!\?;:…，。！？；：…]|—|–"

    # 2. 在断句符号后插入分隔符 |
    text = re.sub(rf"({punct})\s*", r"\1|", text)

    # 3. 特殊处理 " - " 这种显式分隔
    text = re.sub(r"\s-\s", " - |", text)

    # 4. 拆分并清理
    parts = [p.strip() for p in text.split("|") if p.strip()]
    return parts


def chunk_sentence_to_max_words(sentence: str, max_words: int) -> List[str]:
    """
    Break a sentence into chunks of up to max_words words.
    Keep ending punctuation (.,!?,;:) with the last word in a chunk when possible.
    """
    words = sentence.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i+max_words]
        chunk = " ".join(chunk_words)
        chunks.append(chunk)
        i += max_words
    return chunks


def to_subtitle_lines(text: str, max_words: int) -> List[str]:
    sents = split_into_sentences(text)
    lines: List[str] = []
    for s in sents:
        s = s.strip()
        if not s:
            continue
        # If sentence is already short, keep as is; else chunk it.
        wcnt = len(s.split())
        if wcnt <= max_words:
            lines.append(s)
        else:
            lines.extend(chunk_sentence_to_max_words(s, max_words))
    # Final pass: ensure each line <= max_words words (defensive)
    final = []
    for ln in lines:
        ws = ln.split()
        for i in range(0, len(ws), max_words):
            final.append(" ".join(ws[i:i+max_words]))
    return final


def format_timestamp(seconds: float) -> str:
    td = timedelta(seconds=seconds)
    # SRT uses , as the millisecond separator
    base = str(td)
    if "." in base:
        hms, ms = base.split(".")
        ms = (ms + "000")[:3]  # pad to 3 digits
        return f"{hms},{ms}"
    else:
        return f"{base},000"


def build_srt(lines: List[str], total_duration: float, min_gap: float=0.0) -> str:
    if not lines:
        raise ValueError("No subtitle lines produced from input text.")
    per = total_duration / len(lines)
    # If min_gap desired, we could allocate small silence gaps; default 0
    srt_blocks = []
    t = 0.0
    for idx, text in enumerate(lines, start=1):
        start = t
        end = t + per
        s = f"{idx}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{text}\n"
        srt_blocks.append(s)
        t = end + min_gap
    return "\n".join(srt_blocks)


def main():
    parser = argparse.ArgumentParser(description="Convert a text file into a short-phrase SRT.")
    parser.add_argument("-i", "--input", type=str, default=None, help="Input .txt path. If omitted, auto-pick largest .txt in current folder.")
    parser.add_argument("-o", "--output", type=str, default=None, help="Output .srt path. Default: <input_basename>_auto.srt")
    parser.add_argument("-d", "--duration", type=float, default=None, help="Target duration in seconds (e.g., 57). If omitted, you will be prompted.")
    parser.add_argument("--max-words", type=int, default=5, help="Max words per subtitle line (default: 5).")
    parser.add_argument("--encoding", type=str, default="utf-8", help="Text file encoding (default: utf-8).")
    args = parser.parse_args()

    # Determine input file
    inp = args.input
    if not inp:
        inp = find_default_txt()
        if not inp:
            print("ERROR: No input file provided and no .txt found in current directory.", file=sys.stderr)
            sys.exit(1)
        print(f"[AUTO] Using largest .txt in folder: {inp}")

    if not os.path.exists(inp):
        print(f"ERROR: Input file not found: {inp}", file=sys.stderr)
        sys.exit(1)

    # Duration
    duration = args.duration
    if duration is None:
        try:
            raw = input("Enter total duration in seconds (e.g., 57): ").strip()
            duration = float(raw)
        except Exception:
            print("ERROR: Invalid duration input.", file=sys.stderr)
            sys.exit(1)

    if duration <= 0:
        print("ERROR: Duration must be > 0.", file=sys.stderr)
        sys.exit(1)

    # Read and process
    try:
        txt = read_text(inp, args.encoding)
    except Exception as e:
        print(f"ERROR: Failed to read input file: {e}", file=sys.stderr)
        sys.exit(1)

    txt = normalize_text(txt)
    lines = to_subtitle_lines(txt, args.max_words)

    if not lines:
        print("ERROR: No lines generated from text. Check input content.", file=sys.stderr)
        sys.exit(1)

    srt = build_srt(lines, duration)

    # Output path
    outp = args.output
    if not outp:
        base, _ = os.path.splitext(os.path.basename(inp))
        outp = f"{base}_auto.srt"

    try:
        with open(outp, "w", encoding="utf-8") as f:
            f.write(srt)
    except Exception as e:
        print(f"ERROR: Failed to write SRT: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] Wrote SRT: {outp}")
    print(f"[INFO] Lines: {len(lines)} | Duration: {duration}s | Avg per line: {duration/len(lines):.2f}s")


if __name__ == "__main__":
    main()
