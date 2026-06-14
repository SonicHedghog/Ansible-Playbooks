"""Tests for utils/env_loader.py (shared across all skills; tested via fix-pipeline copy)."""

import os
from pathlib import Path

import pytest

from conftest import load_skill_module

mod = load_skill_module("fix-pipeline", "utils.env_loader")
_strip_quotes = mod._strip_quotes
_apply_env_file = mod._apply_env_file
load_env = mod.load_env


# --- _strip_quotes ---


class TestStripQuotes:
    def test_double_quoted(self):
        assert _strip_quotes('"hello"') == "hello"

    def test_single_quoted(self):
        assert _strip_quotes("'hello'") == "hello"

    def test_unquoted(self):
        assert _strip_quotes("hello") == "hello"

    def test_empty_string(self):
        assert _strip_quotes("") == ""

    def test_strips_surrounding_whitespace(self):
        assert _strip_quotes('  "val"  ') == "val"

    def test_mismatched_quotes_not_stripped(self):
        assert _strip_quotes("\"hello'") == "\"hello'"

    def test_single_char_not_stripped(self):
        assert _strip_quotes('"') == '"'

    def test_nested_quotes_preserved(self):
        assert _strip_quotes('"say \'hi\'"') == "say 'hi'"


# --- _apply_env_file ---


class TestApplyEnvFile:
    def test_loads_simple_vars(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("FOO=bar\nBAZ=qux\n")
        monkeypatch.delenv("FOO", raising=False)
        monkeypatch.delenv("BAZ", raising=False)

        result = _apply_env_file(env_file)

        assert result is True
        assert os.environ["FOO"] == "bar"
        assert os.environ["BAZ"] == "qux"

    def test_skips_comments(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("# comment\nKEY=val\n")
        monkeypatch.delenv("KEY", raising=False)

        _apply_env_file(env_file)

        assert os.environ["KEY"] == "val"

    def test_skips_blank_lines(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("\n\nA=1\n\n")
        monkeypatch.delenv("A", raising=False)

        _apply_env_file(env_file)
        assert os.environ["A"] == "1"

    def test_skips_lines_without_equals(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("no_equals_here\nGOOD=yes\n")
        monkeypatch.delenv("GOOD", raising=False)

        _apply_env_file(env_file)
        assert os.environ["GOOD"] == "yes"

    def test_strips_quotes_from_values(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text('Q="quoted"\n')
        monkeypatch.delenv("Q", raising=False)

        _apply_env_file(env_file)
        assert os.environ["Q"] == "quoted"

    def test_does_not_override_by_default(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("EXISTING=new\n")
        monkeypatch.setenv("EXISTING", "old")

        _apply_env_file(env_file)
        assert os.environ["EXISTING"] == "old"

    def test_override_replaces_existing(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("EXISTING=new\n")
        monkeypatch.setenv("EXISTING", "old")

        _apply_env_file(env_file, override=True)
        assert os.environ["EXISTING"] == "new"

    def test_returns_false_for_missing_file(self, tmp_path):
        result = _apply_env_file(tmp_path / "nonexistent")
        assert result is False

    def test_returns_false_for_directory(self, tmp_path):
        result = _apply_env_file(tmp_path)
        assert result is False

    def test_empty_key_skipped(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("=val\nOK=yes\n")
        monkeypatch.delenv("OK", raising=False)

        _apply_env_file(env_file)
        assert os.environ["OK"] == "yes"

    def test_value_with_equals(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("URL=http://host?a=1&b=2\n")
        monkeypatch.delenv("URL", raising=False)

        _apply_env_file(env_file)
        assert os.environ["URL"] == "http://host?a=1&b=2"


# --- load_env ---


class TestLoadEnv:
    def test_finds_env_in_current_dir(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("LOADED=yes\n")
        monkeypatch.delenv("LOADED", raising=False)

        result = load_env(start_dir=tmp_path)

        assert result == env_file
        assert os.environ["LOADED"] == "yes"

    def test_walks_up_to_parent(self, tmp_path, monkeypatch):
        env_file = tmp_path / ".env"
        env_file.write_text("PARENT_VAR=found\n")
        child = tmp_path / "sub" / "deep"
        child.mkdir(parents=True)
        monkeypatch.delenv("PARENT_VAR", raising=False)

        result = load_env(start_dir=child)

        assert result == env_file
        assert os.environ["PARENT_VAR"] == "found"

    def test_returns_none_when_no_env(self, tmp_path):
        child = tmp_path / "empty"
        child.mkdir()
        result = load_env(start_dir=child)
        assert result is None
