"""Tests for URL parsing functions across all skills' git providers."""

import pytest

from conftest import load_skill_module

# fix-pipeline providers
fp_gh = load_skill_module("fix-pipeline", "git_providers.github")
fp_gl = load_skill_module("fix-pipeline", "git_providers.gitlab")

# work-issue providers
wi_gh = load_skill_module("work-issue", "git_providers.github")
wi_gl = load_skill_module("work-issue", "git_providers.gitlab")

# research-issue providers
ri_gh = load_skill_module("research-issue", "git_providers.github")
ri_gl = load_skill_module("research-issue", "git_providers.gitlab")


# --- fix-pipeline GitHub: parse_pipeline_url ---


class TestParseGitHubPipelineUrl:
    parse = staticmethod(fp_gh.parse_pipeline_url)

    def test_valid_url(self):
        owner, repo, run_id = self.parse("https://github.com/octo/repo/actions/runs/12345")
        assert owner == "octo"
        assert repo == "repo"
        assert run_id == 12345

    def test_valid_url_with_trailing_path(self):
        owner, repo, run_id = self.parse("https://github.com/org/proj/actions/runs/99/jobs")
        assert owner == "org"
        assert repo == "proj"
        assert run_id == 99

    def test_strips_whitespace(self):
        owner, repo, run_id = self.parse("  https://github.com/a/b/actions/runs/1  ")
        assert (owner, repo, run_id) == ("a", "b", 1)

    def test_invalid_url_raises(self):
        with pytest.raises(fp_gh.GitHubProviderError):
            self.parse("https://example.com/not/valid")

    def test_gitlab_url_raises(self):
        with pytest.raises(fp_gh.GitHubProviderError):
            self.parse("https://gitlab.com/group/proj/-/pipelines/100")


# --- fix-pipeline GitLab: parse_pipeline_url ---


class TestParseGitLabPipelineUrl:
    parse = staticmethod(fp_gl.parse_pipeline_url)

    def test_valid_url(self):
        host, project, pid = self.parse("https://gitlab.com/group/project/-/pipelines/456")
        assert host == "https://gitlab.com"
        assert project == "group/project"
        assert pid == 456

    def test_self_hosted(self):
        host, project, pid = self.parse("https://git.corp.io/team/sub/repo/-/pipelines/7")
        assert host == "https://git.corp.io"
        assert project == "team/sub/repo"
        assert pid == 7

    def test_strips_trailing_slash(self):
        host, project, pid = self.parse("https://gitlab.com/g/p/-/pipelines/1/")
        assert pid == 1

    def test_invalid_url_raises(self):
        with pytest.raises(fp_gl.GitLabProviderError):
            self.parse("https://github.com/a/b/actions/runs/1")


# --- work-issue GitHub: parse_issue_url ---


class TestParseGitHubIssueUrlWorkIssue:
    parse = staticmethod(wi_gh.parse_issue_url)

    def test_valid_url(self):
        owner, repo, num = self.parse("https://github.com/owner/repo/issues/42")
        assert owner == "owner"
        assert repo == "repo"
        assert num == 42

    def test_with_trailing_path(self):
        owner, repo, num = self.parse("https://github.com/o/r/issues/1/comments")
        assert num == 1

    def test_invalid_url_raises(self):
        with pytest.raises(wi_gh.GitHubProviderError):
            self.parse("https://github.com/owner/repo/pulls/1")


# --- work-issue GitLab: parse_issue_url ---


class TestParseGitLabIssueUrlWorkIssue:
    parse = staticmethod(wi_gl.parse_issue_url)

    def test_valid_url_with_dash(self):
        base, project, iid = self.parse("https://gitlab.com/group/project/-/issues/10")
        assert base == "https://gitlab.com"
        assert project == "group/project"
        assert iid == 10

    def test_valid_url_without_dash(self):
        base, project, iid = self.parse("https://gitlab.com/group/project/issues/5")
        assert base == "https://gitlab.com"
        assert iid == 5

    def test_self_hosted(self):
        base, project, iid = self.parse("https://git.corp.io/ns/sub/repo/-/issues/3")
        assert base == "https://git.corp.io"
        assert iid == 3

    def test_invalid_url_raises(self):
        with pytest.raises(wi_gl.GitLabProviderError):
            self.parse("https://gitlab.com/group/project/-/merge_requests/1")


# --- research-issue GitHub: parse_issue_url ---


class TestParseGitHubIssueUrlResearch:
    parse = staticmethod(ri_gh.parse_issue_url)

    def test_valid_url(self):
        owner, repo, num = self.parse("https://github.com/foo/bar/issues/7")
        assert (owner, repo, num) == ("foo", "bar", 7)

    def test_invalid_raises(self):
        with pytest.raises(ri_gh.GitHubProviderError):
            self.parse("not a url")


# --- research-issue GitLab: parse_issue_url ---


class TestParseGitLabIssueUrlResearch:
    parse = staticmethod(ri_gl.parse_issue_url)

    def test_valid_url(self):
        base, project, iid = self.parse("https://gitlab.com/g/p/-/issues/2")
        assert (base, project, iid) == ("https://gitlab.com", "g/p", 2)

    def test_invalid_raises(self):
        with pytest.raises(ri_gl.GitLabProviderError):
            self.parse("https://gitlab.com/g/p/-/pipelines/1")


# --- fix-pipeline GitHub: _extract_check_run_id ---


class TestExtractCheckRunId:
    extract = staticmethod(fp_gh._extract_check_run_id)

    def test_valid_check_run_url(self):
        job = {"check_run_url": "https://api.github.com/repos/o/r/check-runs/555"}
        assert self.extract(job) == 555

    def test_missing_check_run_url(self):
        assert self.extract({}) is None

    def test_empty_check_run_url(self):
        assert self.extract({"check_run_url": ""}) is None

    def test_invalid_format(self):
        assert self.extract({"check_run_url": "https://api.github.com/repos/o/r/actions/1"}) is None


# --- fix-pipeline GitLab: _encode_project ---


class TestEncodeProject:
    encode = staticmethod(fp_gl._encode_project)

    def test_encodes_slashes(self):
        assert self.encode("group/project") == "group%2Fproject"

    def test_encodes_nested(self):
        assert self.encode("a/b/c") == "a%2Fb%2Fc"

    def test_simple_name(self):
        assert self.encode("project") == "project"
