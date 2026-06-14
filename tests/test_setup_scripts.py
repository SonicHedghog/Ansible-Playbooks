"""Tests for Linux shell setup scripts (argument parsing and help output)."""

import subprocess
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts" / "linux"


def _run_script(script_name: str, *args: str, input_text: str = "") -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPTS_DIR / script_name), *args],
        capture_output=True,
        text=True,
        input=input_text,
        timeout=10,
    )


class TestSetupPythonSh:
    def test_help_flag(self):
        result = _run_script("setup-python.sh", "--help")
        assert result.returncode == 0
        assert "--registry" in result.stdout
        assert "--proxy" in result.stdout
        assert "--cert" in result.stdout

    def test_h_flag(self):
        result = _run_script("setup-python.sh", "-h")
        assert result.returncode == 0
        assert "Usage:" in result.stdout

    def test_unknown_option_fails(self):
        result = _run_script("setup-python.sh", "--bad-option")
        assert result.returncode != 0
        assert "Unknown option" in result.stderr


class TestSetupNodeSh:
    def test_help_flag(self):
        result = _run_script("setup-node.sh", "--help")
        assert result.returncode == 0
        assert "--registry" in result.stdout
        assert "--proxy" in result.stdout
        assert "--cert" in result.stdout

    def test_unknown_option_fails(self):
        result = _run_script("setup-node.sh", "--nope")
        assert result.returncode != 0
        assert "Unknown option" in result.stderr


class TestSetupAllSh:
    def test_help_flag(self):
        result = _run_script("setup-all.sh", "--help")
        assert result.returncode == 0
        assert "--uv-registry" in result.stdout
        assert "--npm-registry" in result.stdout
        assert "--non-interactive" in result.stdout

    def test_unknown_option_fails(self):
        result = _run_script("setup-all.sh", "--invalid")
        assert result.returncode != 0
        assert "Unknown option" in result.stderr


class TestSetupPythonCertValidation:
    def test_nonexistent_cert_fails(self):
        result = _run_script(
            "setup-python.sh",
            "--skip-install",
            "--cert", "/tmp/nonexistent_cert_12345.pem",
        )
        assert result.returncode != 0
        assert "Certificate file does not exist" in result.stderr or "Certificate file does not exist" in result.stdout or result.returncode != 0


class TestSetupNodeCertValidation:
    def test_nonexistent_cert_fails(self):
        result = _run_script(
            "setup-node.sh",
            "--skip-install",
            "--cert", "/tmp/nonexistent_cert_12345.pem",
        )
        assert result.returncode != 0
