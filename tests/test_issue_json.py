"""Tests for work-issue/scripts/utils/issue_json.py"""

import json

import pytest

from conftest import load_skill_module

mod = load_skill_module("work-issue", "utils.issue_json")
read_issue_json = mod.read_issue_json


class TestReadIssueJson:
    def test_reads_utf8_file(self, tmp_path):
        data = {"issue_number": 1, "title": "hello"}
        f = tmp_path / "issue.json"
        f.write_text(json.dumps(data), encoding="utf-8")

        result = read_issue_json(str(f))
        assert result == data

    def test_reads_utf8_bom_file(self, tmp_path):
        data = {"issue_number": 2}
        f = tmp_path / "issue.json"
        f.write_bytes(b"\xef\xbb\xbf" + json.dumps(data).encode("utf-8"))

        result = read_issue_json(str(f))
        assert result == data

    def test_reads_utf16_file(self, tmp_path):
        data = {"issue_number": 3}
        f = tmp_path / "issue.json"
        f.write_bytes(json.dumps(data).encode("utf-16"))

        result = read_issue_json(str(f))
        assert result == data

    def test_raises_on_unparseable_file(self, tmp_path):
        f = tmp_path / "bad.json"
        f.write_bytes(b"\x80\x81\x82\x83")

        with pytest.raises(ValueError, match="Unable to parse"):
            read_issue_json(str(f))

    def test_reads_stdin(self, monkeypatch):
        import io
        data = {"issue_number": 4}
        monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(data)))

        result = read_issue_json("-")
        assert result == data

    def test_empty_stdin_raises(self, monkeypatch):
        import io
        monkeypatch.setattr("sys.stdin", io.StringIO(""))

        with pytest.raises(ValueError, match="No JSON"):
            read_issue_json("-")
