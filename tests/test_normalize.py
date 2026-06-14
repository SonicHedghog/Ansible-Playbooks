"""Tests for utils/normalize.py from work-issue and research-issue skills."""

import pytest

from conftest import load_skill_module

wi_mod = load_skill_module("work-issue", "utils.normalize")
ri_mod = load_skill_module("research-issue", "utils.normalize")


# --- work-issue _normalize_labels ---


class TestNormalizeLabelsWorkIssue:
    _normalize_labels = staticmethod(wi_mod._normalize_labels)

    def test_none_returns_empty(self):
        assert self._normalize_labels(None) == []

    def test_string_labels(self):
        assert self._normalize_labels(["bug", "enhancement"]) == ["bug", "enhancement"]

    def test_dict_labels_with_name(self):
        labels = [{"name": "bug"}, {"name": "feature"}]
        assert self._normalize_labels(labels) == ["bug", "feature"]

    def test_dict_labels_with_title(self):
        labels = [{"title": "urgent"}]
        assert self._normalize_labels(labels) == ["urgent"]

    def test_mixed_labels(self):
        labels = ["plain", {"name": "from_dict"}]
        assert self._normalize_labels(labels) == ["plain", "from_dict"]

    def test_non_list_returns_empty(self):
        assert self._normalize_labels("not a list") == []

    def test_dict_without_name_or_title_skipped(self):
        labels = [{"id": 1}]
        assert self._normalize_labels(labels) == []

    def test_empty_list(self):
        assert self._normalize_labels([]) == []


# --- work-issue normalize_issue_data ---


class TestNormalizeIssueDataWorkIssue:
    normalize = staticmethod(wi_mod.normalize_issue_data)

    def test_basic_normalization(self):
        data = {"repo": "owner/repo", "issue_number": 42, "title": "Fix bug", "description": "Details", "labels": ["bug"]}
        result = self.normalize("github", data)
        assert result["provider"] == "github"
        assert result["repo"] == "owner/repo"
        assert result["issue_number"] == 42
        assert result["title"] == "Fix bug"
        assert result["description"] == "Details"
        assert result["labels"] == ["bug"]

    def test_missing_issue_number_raises(self):
        with pytest.raises(ValueError, match="issue_number"):
            self.normalize("github", {"repo": "r"})

    def test_defaults_for_missing_fields(self):
        data = {"issue_number": 1}
        result = self.normalize("github", data)
        assert result["title"] == ""
        assert result["description"] == ""
        assert result["labels"] == []

    def test_gitlab_includes_base_url(self):
        data = {"issue_number": 5, "base_url": "https://gitlab.example.com"}
        result = self.normalize("gitlab", data)
        assert result["base_url"] == "https://gitlab.example.com"

    def test_github_excludes_base_url(self):
        data = {"issue_number": 5, "base_url": "https://github.com"}
        result = self.normalize("github", data)
        assert "base_url" not in result

    def test_issue_number_coerced_to_int(self):
        data = {"issue_number": "99"}
        result = self.normalize("github", data)
        assert result["issue_number"] == 99
        assert isinstance(result["issue_number"], int)


# --- research-issue _normalize_labels ---


class TestNormalizeLabelsResearchIssue:
    _normalize_labels = staticmethod(ri_mod._normalize_labels)

    def test_none_returns_empty(self):
        assert self._normalize_labels(None) == []

    def test_string_labels(self):
        assert self._normalize_labels(["a", "b"]) == ["a", "b"]

    def test_dict_labels(self):
        assert self._normalize_labels([{"name": "x"}]) == ["x"]


# --- research-issue normalize_issue_data (includes web_url) ---


class TestNormalizeIssueDataResearchIssue:
    normalize = staticmethod(ri_mod.normalize_issue_data)

    def test_includes_web_url(self):
        data = {"issue_number": 1, "web_url": "https://github.com/o/r/issues/1"}
        result = self.normalize("github", data)
        assert result["web_url"] == "https://github.com/o/r/issues/1"

    def test_web_url_defaults_to_empty(self):
        data = {"issue_number": 1}
        result = self.normalize("github", data)
        assert result["web_url"] == ""
