"""Unit tests for the transcript QA helpers."""

import unittest

from src.transcript_qa import (
    analyze_transcript,
    find_filler_words,
    find_repeated_words,
    has_terminal_punctuation,
)


class TranscriptQATests(unittest.TestCase):
    def test_finds_indonesian_and_english_fillers(self):
        findings = find_filler_words("Um, saya pikir, uh, ini benar.")
        self.assertEqual([item["word"].casefold() for item in findings], ["um", "uh"])

    def test_finds_adjacent_repetition_case_insensitively(self):
        findings = find_repeated_words("Saya saya sudah siap. Baik, baik.")
        self.assertEqual(len(findings), 2)

    def test_does_not_join_words_across_lines(self):
        findings = find_repeated_words("saya\nsaya")
        self.assertEqual(findings, [])

    def test_terminal_punctuation(self):
        self.assertTrue(has_terminal_punctuation("Sudah selesai.  "))
        self.assertFalse(has_terminal_punctuation("Belum selesai"))

    def test_analysis_counts_and_flags(self):
        report = analyze_transcript("Um, halo. Saya saya siap")
        self.assertEqual(report["word_count"], 5)
        self.assertEqual(report["sentence_estimate"], 1)
        self.assertEqual(len(report["filler_words"]), 1)
        self.assertEqual(len(report["repeated_words"]), 1)
        self.assertFalse(report["has_terminal_punctuation"])

    def test_empty_transcript(self):
        report = analyze_transcript("  \n")
        self.assertTrue(report["is_empty"])
        self.assertEqual(report["word_count"], 0)


if __name__ == "__main__":
    unittest.main()
