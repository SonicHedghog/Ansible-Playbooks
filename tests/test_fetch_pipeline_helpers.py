"""Tests for pure helper functions in fix-pipeline/scripts/fetch_pipeline.py"""

import sys
from pathlib import Path

import pytest

from conftest import load_skill_module

mod = load_skill_module("fix-pipeline", "fetch_pipeline")
detect_provider = mod.detect_provider
_write_file = mod._write_file
_to_markdown = mod._to_markdown


# --- detect_provider ---


class TestDetectProvider:
    def test_github_actions_url(self):
        assert detect_provider("https://github.com/org/repo/actions/runs/123") == "github"

    def test_gitlab_pipeline_url(self):
        assert detect_provider("https://gitlab.com/group/proj/-/pipelines/456") == "gitlab"

    def test_self_hosted_gitlab(self):
        assert detect_provider("https://git.corp.io/team/repo/-/pipelines/7") == "gitlab"

    def test_unsupported_raises(self):
        with pytest.raises(ValueError, match="Unsupported"):
            detect_provider("https://bitbucket.org/team/repo/pipelines/1")

    def test_plain_github_url_not_actions(self):
        with pytest.raises(ValueError):
            detect_provider("https://github.com/org/repo")


# --- _write_file ---


class TestWriteFile:
    def test_writes_content(self, tmp_path):
        out = tmp_path / "out.txt"
        _write_file(str(out), "hello")
        assert out.read_text() == "hello"

    def test_creates_parent_dirs(self, tmp_path):
        out = tmp_path / "a" / "b" / "out.txt"
        _write_file(str(out), "nested")
        assert out.read_text() == "nested"

    def test_none_path_is_noop(self):
        _write_file(None, "ignored")

    def test_empty_path_is_noop(self):
        _write_file("", "ignored")


# --- _to_markdown ---


class TestToMarkdown:
    def test_basic_structure(self):
        data = {
            "provider": "github",
            "repo": "org/repo",
            "pipeline_url": "https://github.com/org/repo/actions/runs/1",
            "branch": "main",
            "sha": "abc123",
            "status": "completed",
            "error_signature_groups": [],
        }
        md = _to_markdown(data)
        assert "# fix-pipeline report" in md
        assert "## Pipeline" in md
        assert "github" in md
        assert "org/repo" in md
        assert "No failed jobs were detected." in md

    def test_with_error_groups(self):
        data = {
            "provider": "github",
            "repo": "o/r",
            "pipeline_url": "url",
            "branch": "main",
            "sha": "abc",
            "status": "failed",
            "error_signature_groups": [
                {
                    "error_signature": "build timeout",
                    "count": 2,
                    "jobs": [
                        {"name": "build", "stage": "ci", "status": "failed", "annotation_summary": {"warning_count": 1}},
                    ],
                },
            ],
        }
        md = _to_markdown(data)
        assert "### Group 1" in md
        assert "build timeout" in md
        assert "occurrences: 2" in md
        assert "warnings=1" in md

    def test_recommended_next_step_always_present(self):
        data = {"provider": "", "repo": "", "pipeline_url": "", "branch": "", "sha": "", "status": "", "error_signature_groups": []}
        md = _to_markdown(data)
        assert "## Recommended next step" in md
