"""Tests for work-issue/scripts/edit_pr.py helper functions."""

from conftest import load_skill_module

mod = load_skill_module("work-issue", "edit_pr")
_normalize_cli_text = mod._normalize_cli_text


class TestNormalizeCliText:
    def test_none_returns_none(self):
        assert _normalize_cli_text(None) is None

    def test_literal_backslash_n(self):
        assert _normalize_cli_text("line1\\nline2") == "line1\nline2"

    def test_literal_backslash_r_n(self):
        assert _normalize_cli_text("a\\r\\nb") == "a\nb"

    def test_no_escapes(self):
        assert _normalize_cli_text("plain") == "plain"

    def test_empty_string(self):
        assert _normalize_cli_text("") == ""

    def test_multiple_newlines(self):
        assert _normalize_cli_text("a\\nb\\nc") == "a\nb\nc"

    def test_mixed_escapes(self):
        assert _normalize_cli_text("a\\r\\nb\\nc") == "a\nb\nc"
