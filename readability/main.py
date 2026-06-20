#!/usr/bin/env python3
"""CLI entry point for readability-cli."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from readability.analyzer import (
    AnalysisResult,
    analyze_text,
    dale_chall_label,
    flesch_label,
)


def format_report(filename: str, result: AnalysisResult) -> str:
    """Format a human-readable report."""
    s = result.stats
    sc = result.scores

    lines = [
        f"┌{'─' * 50}┐",
        f"│  readability-cli — Text Analysis Report{' ' * 9}│",
        f"├{'─' * 50}┤",
        f"│  File:            {filename:<30}│",
        f"│  Words:           {s.words:<30,}│",
        f"│  Sentences:       {s.sentences:<30,}│",
        f"│  Syllables:       {s.syllables:<30,}│",
        f"│  Characters:      {s.characters:<30,}│",
        f"│  Avg Words/Sent:  {(s.words / max(s.sentences, 1)):<30.1f}│",
        f"│  Avg Syls/Word:   {(s.syllables / max(s.words, 1)):<30.2f}│",
        f"├{'─' * 50}┤",
        f"│  Flesch Reading Ease:   {sc.flesch_reading_ease:>6}  ({flesch_label(sc.flesch_reading_ease):<17})│",
        f"│  Flesch-Kincaid Grade:  {sc.flesch_kincaid_grade:>6}                   │",
        f"│  Gunning Fog Index:     {sc.gunning_fog:>6}                   │",
        f"│  Coleman-Liau Index:    {sc.coleman_liau:>6}                   │",
        f"│  SMOG Index:            {sc.smog:>6}                   │",
        f"│  ARI:                   {sc.ari:>6}                   │",
        f"│  Dale-Chall Score:      {sc.dale_chall:>6}  ({dale_chall_label(sc.dale_chall):<17})│",
        f"└{'─' * 50}┘",
    ]
    return "\n".join(lines)


def format_json(filename: str, result: AnalysisResult) -> str:
    """Format result as JSON."""
    s = result.stats
    sc = result.scores
    return json.dumps(
        {
            "file": filename,
            "stats": {
                "words": s.words,
                "sentences": s.sentences,
                "syllables": s.syllables,
                "characters": s.characters,
                "avg_words_per_sentence": round(s.words / max(s.sentences, 1), 1),
                "avg_syllables_per_word": round(s.syllables / max(s.words, 1), 2),
            },
            "scores": {
                "flesch_reading_ease": sc.flesch_reading_ease,
                "flesch_reading_ease_label": flesch_label(sc.flesch_reading_ease),
                "flesch_kincaid_grade": sc.flesch_kincaid_grade,
                "gunning_fog": sc.gunning_fog,
                "coleman_liau": sc.coleman_liau,
                "smog": sc.smog,
                "ari": sc.ari,
                "dale_chall": sc.dale_chall,
                "dale_chall_label": dale_chall_label(sc.dale_chall),
            },
        },
        indent=2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="readability",
        description="Analyze text readability using multiple formulas.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        default=["-"],
        help="Files to analyze. Use '-' for stdin (default).",
    )
    parser.add_argument(
        "--metric",
        "-m",
        choices=[
            "flesch-reading-ease",
            "flesch-kincaid",
            "gunning-fog",
            "coleman-liau",
            "smog",
            "ari",
            "dale-chall",
        ],
        help="Show only a specific metric.",
    )
    parser.add_argument(
        "--json",
        "-j",
        action="store_true",
        help="Output results as JSON.",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version="readability-cli 0.1.0",
    )

    args = parser.parse_args()

    metric_map = {
        "flesch-reading-ease": "flesch_reading_ease",
        "flesch-kincaid": "flesch_kincaid_grade",
        "gunning-fog": "gunning_fog",
        "coleman-liau": "coleman_liau",
        "smog": "smog",
        "ari": "ari",
        "dale-chall": "dale_chall",
    }

    for filepath in args.files:
        if filepath == "-":
            text = sys.stdin.read()
            display_name = "stdin"
        else:
            p = Path(filepath)
            if not p.exists():
                print(f"Error: file not found: {filepath}", file=sys.stderr)
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            display_name = p.name

        result = analyze_text(text)

        if args.metric:
            attr = metric_map[args.metric]
            value = getattr(result.scores, attr)
            print(f"{args.metric}: {value}")
        elif args.json:
            print(format_json(display_name, result))
        else:
            print(format_report(display_name, result))


if __name__ == "__main__":
    main()
