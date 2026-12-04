# Indonesian Transcription QA Toolkit

[![Transcript QA tests](https://github.com/itscintaputri/indonesian-transcription-qa/actions/workflows/quality-check.yml/badge.svg)](https://github.com/itscintaputri/indonesian-transcription-qa/actions/workflows/quality-check.yml)

A small, beginner-friendly Python command-line tool that checks a transcript for items worth reviewing before delivery.

It is designed as a portfolio learning project for transcription, proofreading, and quality assurance. It uses **no paid APIs and no third-party Python packages**.

## What it does

Given a UTF-8 text transcript, the checker:
- counts words and estimates sentence count;
- flags configured conversational filler words (for example, "um", "uh", "eee", "em", "eh", and "anu");
- flags adjacent repeated words (for example, "saya saya");
- checks whether the transcript ends with terminal punctuation;
- prints a readable report and can save that report to a file.

It deliberately **flags possible issues instead of silently rewriting the speaker's words**.

## Quick start

You need Python 3.10 or newer.

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

```bash
python src/transcript_qa.py samples/raw_transcript.txt
```

Save the report:

```bash
python src/transcript_qa.py samples/raw_transcript.txt --output reports/my_qa_report.txt
```

Use strict mode to return exit code 1 when review flags are found (useful in automated checks):

```bash
python src/transcript_qa.py samples/raw_transcript.txt --strict
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

No installation step is needed: the project uses only Python's standard library.

## Example input

The raw sample contains conversational fillers, an adjacent repeated word, and no final punctuation:

```text
Um, selamat pagi semuanya.
Jadi, kita akan mulai rapat, eh, setelah semua peserta hadir.
Saya saya sudah menyiapkan agenda.
Tolong, uh, periksa dokumennya terlebih dahulu
```

Compare it with `samples/clean_transcript.txt`. The cleaned version is an illustrative editorial choice, not an automatically generated "correct answer".

## Understanding the report

| Check | Meaning | Important limitation |
|---|---|---|
| Word count | Counts word-like tokens | Does not prove that every word matches the recording |
| Sentence estimate | Counts terminal punctuation marks | Abbreviations and unusual punctuation can affect the estimate |
| Filler-word flags | Finds words in the configurable review list | A flagged word may be meaningful in context |
| Repeated-word flags | Finds adjacent identical words | Repetition may be intentional and should be checked against audio |
| Final punctuation | Checks the transcript ending | Does not proofread all punctuation |

## Project structure

```text
indonesian-transcription-qa/
├── .github/
│   └── workflows/
│       └── quality-check.yml
├── README.md
├── requirements.txt
├── .gitignore
├── samples/
│   ├── raw_transcript.txt
│   └── clean_transcript.txt
├── reports/
│   └── sample_qa_report.txt
├── src/
│   ├── __init__.py
│   └── transcript_qa.py
└── tests/
    └── test_transcript_qa.py
```

## How to extend it

Beginner-friendly ideas:
1. Add another filler word to `FILLER_WORDS`.
2. Write a unit test for the new word.
3. Add a check for inconsistent speaker-label formatting.
4. Add CSV export for QA findings.
5. Compare a manually verified transcript with a reference transcript before attempting a Word Error Rate (WER) calculation.

## What this tool does not do

- It does not listen to audio or perform speech recognition.
- It does not calculate Word Error Rate (WER). WER requires a trusted reference transcript.
- It does not decide whether a filler or repeated word should be deleted.
- It does not replace human proofreading or listening review.

Use synthetic, self-recorded, or properly licensed samples. Do not upload confidential client recordings or personal data to a public repository.

## GitHub Actions

Every push and pull request runs the unit tests automatically using GitHub Actions. Open the **Actions** tab to see the workflow run and its logs.

## Portfolio note

This is an independent practice project demonstrating basic Python, text processing, command-line usage, test writing, and a cautious QA workflow. It is not a claim of paid client work.

Built by [@itscintaputri](https://github.com/itscintaputri).
