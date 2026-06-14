"""Tests for fix-pipeline/scripts/utils/error_signature.py"""

from conftest import load_skill_module

mod = load_skill_module("fix-pipeline", "utils.error_signature")
_clean_line = mod._clean_line
derive_error_signature = mod.derive_error_signature
trim_log_excerpt = mod.trim_log_excerpt
group_signatures = mod.group_signatures


# --- _clean_line ---


class TestCleanLine:
    def test_strips_ansi_codes(self):
        assert _clean_line("\x1b[31mERROR\x1b[0m") == "ERROR"

    def test_strips_whitespace(self):
        assert _clean_line("  hello  ") == "hello"

    def test_strips_ansi_and_whitespace(self):
        assert _clean_line("  \x1b[1;32mOK\x1b[0m  ") == "OK"

    def test_empty_string(self):
        assert _clean_line("") == ""

    def test_no_ansi(self):
        assert _clean_line("plain text") == "plain text"

    def test_multiple_ansi_sequences(self):
        assert _clean_line("\x1b[1m\x1b[31mred bold\x1b[0m") == "red bold"


# --- derive_error_signature ---


class TestDeriveErrorSignature:
    def test_empty_log(self):
        assert derive_error_signature("") == "No log lines captured"

    def test_whitespace_only(self):
        assert derive_error_signature("   \n  \n  ") == "No log lines captured"

    def test_matches_error_keyword(self):
        log = "Step 1 OK\nStep 2 OK\nERROR: build failed\nDone"
        sig = derive_error_signature(log)
        assert "ERROR" in sig

    def test_matches_exception_keyword(self):
        log = "Starting\nSome exception occurred here\nDone"
        sig = derive_error_signature(log)
        assert "exception" in sig.lower()

    def test_matches_traceback_keyword(self):
        log = "line 1\nTraceback (most recent call last):\nDone"
        sig = derive_error_signature(log)
        assert "Traceback" in sig

    def test_matches_failed_keyword(self):
        log = "ok\nTest failed with code 1"
        sig = derive_error_signature(log)
        assert "failed" in sig.lower()

    def test_matches_fatal_keyword(self):
        log = "info\nfatal: not a git repository"
        sig = derive_error_signature(log)
        assert "fatal" in sig.lower()

    def test_matches_lint_keyword(self):
        log = "checking\nlint warning on line 42"
        sig = derive_error_signature(log)
        assert "lint" in sig.lower()

    def test_prefers_last_error_line(self):
        log = "ERROR: first\nwarning\nERROR: second"
        sig = derive_error_signature(log)
        assert "second" in sig

    def test_falls_back_to_last_line(self):
        log = "step 1 ok\nstep 2 ok\nall good"
        sig = derive_error_signature(log)
        assert sig == "all good"

    def test_truncates_at_220(self):
        log = "ERROR: " + "x" * 300
        sig = derive_error_signature(log)
        assert len(sig) <= 220

    def test_strips_ansi_from_matched_line(self):
        log = "ok\n\x1b[31mERROR: something\x1b[0m"
        sig = derive_error_signature(log)
        assert "\x1b" not in sig
        assert "ERROR" in sig


# --- trim_log_excerpt ---


class TestTrimLogExcerpt:
    def test_empty_log(self):
        assert trim_log_excerpt("") == ""

    def test_whitespace_only(self):
        assert trim_log_excerpt("  \n  \n") == ""

    def test_returns_last_n_lines(self):
        lines = [f"line {i}" for i in range(100)]
        log = "\n".join(lines)
        result = trim_log_excerpt(log, max_lines=10)
        result_lines = result.split("\n")
        assert len(result_lines) == 10
        assert result_lines[-1] == "line 99"

    def test_fewer_lines_than_max(self):
        log = "a\nb\nc"
        result = trim_log_excerpt(log, max_lines=80)
        assert result == "a\nb\nc"

    def test_strips_ansi(self):
        log = "\x1b[32mOK\x1b[0m"
        result = trim_log_excerpt(log)
        assert result == "OK"

    def test_skips_empty_lines(self):
        log = "a\n\n\nb\n\nc"
        result = trim_log_excerpt(log)
        assert result == "a\nb\nc"

    def test_default_max_lines_80(self):
        lines = [f"line {i}" for i in range(200)]
        log = "\n".join(lines)
        result = trim_log_excerpt(log)
        assert len(result.split("\n")) == 80


# --- group_signatures ---


class TestGroupSignatures:
    def test_empty_input(self):
        assert group_signatures([]) == []

    def test_single_job(self):
        jobs = [{"error_signature": "timeout", "id": 1, "name": "build", "stage": "ci", "status": "failed", "web_url": "http://x"}]
        groups = group_signatures(jobs)
        assert len(groups) == 1
        assert groups[0]["error_signature"] == "timeout"
        assert groups[0]["count"] == 1
        assert len(groups[0]["jobs"]) == 1

    def test_groups_same_signature(self):
        jobs = [
            {"error_signature": "timeout", "id": 1, "name": "build1", "stage": "ci", "status": "failed", "web_url": ""},
            {"error_signature": "timeout", "id": 2, "name": "build2", "stage": "ci", "status": "failed", "web_url": ""},
        ]
        groups = group_signatures(jobs)
        assert len(groups) == 1
        assert groups[0]["count"] == 2

    def test_different_signatures(self):
        jobs = [
            {"error_signature": "timeout", "id": 1, "name": "a", "stage": "", "status": "", "web_url": ""},
            {"error_signature": "oom", "id": 2, "name": "b", "stage": "", "status": "", "web_url": ""},
        ]
        groups = group_signatures(jobs)
        assert len(groups) == 2

    def test_sorts_by_count_descending(self):
        jobs = [
            {"error_signature": "rare", "id": 1, "name": "a", "stage": "", "status": "", "web_url": ""},
            {"error_signature": "common", "id": 2, "name": "b", "stage": "", "status": "", "web_url": ""},
            {"error_signature": "common", "id": 3, "name": "c", "stage": "", "status": "", "web_url": ""},
        ]
        groups = group_signatures(jobs)
        assert groups[0]["error_signature"] == "common"
        assert groups[0]["count"] == 2
        assert groups[1]["error_signature"] == "rare"
        assert groups[1]["count"] == 1

    def test_missing_signature_uses_default(self):
        jobs = [{"id": 1, "name": "x", "stage": "", "status": "", "web_url": ""}]
        groups = group_signatures(jobs)
        assert groups[0]["error_signature"] == "Unknown failure signature"

    def test_none_signature_uses_default(self):
        jobs = [{"error_signature": None, "id": 1, "name": "x", "stage": "", "status": "", "web_url": ""}]
        groups = group_signatures(jobs)
        assert groups[0]["error_signature"] == "Unknown failure signature"

    def test_job_fields_extracted(self):
        jobs = [{"error_signature": "e", "id": 42, "name": "lint", "stage": "test", "status": "failed", "web_url": "http://example.com"}]
        group = group_signatures(jobs)[0]
        job = group["jobs"][0]
        assert job["id"] == 42
        assert job["name"] == "lint"
        assert job["stage"] == "test"
        assert job["status"] == "failed"
        assert job["web_url"] == "http://example.com"
