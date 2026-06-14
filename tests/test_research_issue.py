"""Tests for research-issue/scripts/research_issue.py helper functions."""

from conftest import load_skill_module

mod = load_skill_module("research-issue", "research_issue")
_build_comment = mod._build_comment


class TestBuildComment:
    def test_basic_structure(self):
        comment = _build_comment("Summary here.", {"title": "Fix login"})
        assert "## Preliminary Research" in comment
        assert "Fix login" in comment
        assert "Summary here." in comment

    def test_missing_title(self):
        comment = _build_comment("Body.", {})
        assert "(title unavailable)" in comment

    def test_empty_title(self):
        comment = _build_comment("Body.", {"title": ""})
        assert "(title unavailable)" in comment

    def test_strips_summary_whitespace(self):
        comment = _build_comment("  text  ", {"title": "T"})
        assert "text" in comment

    def test_ends_with_newline(self):
        comment = _build_comment("x", {"title": "T"})
        assert comment.endswith("\n")

    def test_contains_focus_line(self):
        comment = _build_comment("x", {"title": "T"})
        assert "Preliminary research summary for implementation planning." in comment
