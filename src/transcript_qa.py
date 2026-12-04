"""Simple quality checks for UTF-8 transcription text.

This tool flags possible review items. It does not edit transcripts or
determine whether a flagged word is truly an error.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


# Add or remove words here as you learn the language patterns in your data.
# Every flag is a prompt for human review, not an automatic deletion rule.
FILLER_WORDS = {"um", "uh", "eee", "em", "eh", "anu"}


def get_words(text: str) -> list[str]:
    """Return word-like tokens, preserving Indonesian letters."""
    return re.findall(r"[^\W_]+", text, flags=re.UNICODE)


def find_filler_words(text: str) -> list[dict[str, int | str]]:
    """Find configured filler words and report their line numbers."""
    findings: list[dict[str, int | str]] = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        for word in get_words(line):
            if word.casefold() in FILLER_WORDS:
                findings.append({"line": line_number, "word": word})

    return findings


def find_repeated_words(text: str) -> list[dict[str, int | str]]:
    """Find adjacent identical words on the same line."""
    findings: list[dict[str, int | str]] = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        words = get_words(line)

        for previous, current in zip(words, words[1:]):
            if previous.casefold() == current.casefold():
                findings.append(
                    {
                        "line": line_number,
                        "word": current,
                    }
                )

    return findings


def has_terminal_punctuation(text: str) -> bool:
    """Check whether the final non-space character ends a sentence."""
    return bool(re.search(r'[.!?]["\'”’)*\]]*\s*$', text))


def analyze_transcript(text: str) -> dict:
    """Run all checks and return raw counts and review findings."""
    words = get_words(text)
    sentence_marks = re.findall(r"[.!?]+", text)

    return {
        "word_count": len(words),
        # This is an estimate: abbreviations and unusual punctuation matter.
        "sentence_estimate": len(sentence_marks) if sentence_marks else (1 if words else 0),
        "filler_words": find_filler_words(text),
        "repeated_words": find_repeated_words(text),
        "has_terminal_punctuation": has_terminal_punctuation(text) if text.strip() else False,
        "is_empty": not bool(text.strip()),
    }


def format_report(report: dict, filename: str) -> str:
    """Turn analysis results into a readable plain-text report."""
    lines = [
        "INDONESIAN TRANSCRIPTION — QA REPORT",
        "=" * 42,
        f"File: {filename}",
        f"Word count: {report['word_count']}",
        f"Estimated sentences: {report['sentence_estimate']}",
        "",
        "REVIEW FLAGS",
        "-" * 42,
    ]

    if report["is_empty"]:
        lines.append("• Transcript is empty.")
    else:
        fillers = report["filler_words"]
        repeats = report["repeated_words"]

        if fillers:
            for item in fillers:
                lines.append(f"• Possible filler '{item['word']}' on line {item['line']}.")
        else:
            lines.append("• No configured filler words found.")

        if repeats:
            for item in repeats:
                lines.append(
                    f"• Possible repeated word '{item['word']}' on line {item['line']}."
                )
        else:
            lines.append("• No adjacent repeated words found.")

        if report["has_terminal_punctuation"]:
            lines.append("• Final punctuation: present.")
        else:
            lines.append("• Final punctuation: missing or needs review.")

    lines.extend(
        [
            "",
            "IMPORTANT",
            "These are automated review prompts, not proof of transcription errors.",
            "Listen to the source audio and preserve the speaker's intended meaning.",
            "This tool does not perform speech recognition or calculate WER.",
        ]
    )

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Flag possible review items in a UTF-8 transcript."
    )
    parser.add_argument("transcript", type=Path, help="Path to a .txt transcript")
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path where the plain-text QA report will be saved",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 when review flags are found",
    )
    args = parser.parse_args(argv)

    try:
        text = args.transcript.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Error: file not found: {args.transcript}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print("Error: transcript must be saved as UTF-8 text.", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"Error reading transcript: {error}", file=sys.stderr)
        return 2

    report_data = analyze_transcript(text)
    report_text = format_report(report_data, str(args.transcript))
    print(report_text)

    if args.output:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report_text + "\n", encoding="utf-8")
        except OSError as error:
            print(f"Error saving report: {error}", file=sys.stderr)
            return 2
        print(f"\nReport saved to: {args.output}")

    has_flags = (
        report_data["is_empty"]
        or bool(report_data["filler_words"])
        or bool(report_data["repeated_words"])
        or not report_data["has_terminal_punctuation"]
    )

    return 1 if args.strict and has_flags else 0


if __name__ == "__main__":
    raise SystemExit(main())
