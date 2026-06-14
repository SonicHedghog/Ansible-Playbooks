"""Tests for detect_provider() in work-issue and research-issue fetch scripts."""

import pytest

from conftest import load_skill_module

wi_fetch = load_skill_module("work-issue", "fetch_issue")
ri_fetch = load_skill_module("research-issue", "fetch_issue")
ri_research = load_skill_module("research-issue", "research_issue")


class TestDetectProviderWorkIssue:
    detect = staticmethod(wi_fetch.detect_provider)

    def test_github(self):
        assert self.detect("https://github.com/o/r/issues/1") == "github"

    def test_gitlab(self):
        assert self.detect("https://gitlab.com/g/p/-/issues/1") == "gitlab"

    def test_self_hosted_gitlab_path_based(self):
        assert self.detect("https://git.corp.io/g/p/-/issues/1") == "gitlab"

    def test_unsupported(self):
        with pytest.raises(ValueError, match="Unsupported"):
            self.detect("https://bitbucket.org/team/repo/issues/1")


class TestDetectProviderResearchFetch:
    detect = staticmethod(ri_fetch.detect_provider)

    def test_github(self):
        assert self.detect("https://github.com/o/r/issues/1") == "github"

    def test_gitlab(self):
        assert self.detect("https://gitlab.com/g/p/-/issues/1") == "gitlab"

    def test_unsupported(self):
        with pytest.raises(ValueError, match="Unsupported"):
            self.detect("https://example.com/issue/1")


class TestDetectProviderResearchIssue:
    detect = staticmethod(ri_research.detect_provider)

    def test_github(self):
        assert self.detect("https://github.com/o/r/issues/1") == "github"

    def test_gitlab(self):
        assert self.detect("https://gitlab.com/g/p/-/issues/1") == "gitlab"

    def test_unsupported(self):
        with pytest.raises(ValueError, match="Unsupported"):
            self.detect("https://other.com/issues/1")
