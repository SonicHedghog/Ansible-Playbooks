#!/usr/bin/env bash
# Shared utility functions for Linux bootstrap scripts.
# Source this file at the top of each setup script:
#   source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

set -euo pipefail

# ---------------------------------------------------------------------------
# upsert_export KEY VALUE
# Persist an environment variable export in ~/.profile, replacing any existing
# line for the same key.
# ---------------------------------------------------------------------------
upsert_export() {
  local key="$1"
  local value="$2"
  local profile_file="$HOME/.profile"
  local escaped_value

  escaped_value="${value//\"/\\\"}"
  touch "$profile_file"
  grep -v "^export ${key}=" "$profile_file" > "${profile_file}.tmp" || true
  mv "${profile_file}.tmp" "$profile_file"
  printf 'export %s="%s"\n' "$key" "$escaped_value" >> "$profile_file"
}

# ---------------------------------------------------------------------------
# configure_proxy PROXY_URL
# Set HTTP_PROXY and HTTPS_PROXY in the current session and persist them.
# ---------------------------------------------------------------------------
configure_proxy() {
  local proxy="$1"
  if [[ -z "$proxy" ]]; then
    return
  fi

  upsert_export "HTTP_PROXY" "$proxy"
  upsert_export "HTTPS_PROXY" "$proxy"
  export HTTP_PROXY="$proxy"
  export HTTPS_PROXY="$proxy"
  echo "Configured HTTP_PROXY and HTTPS_PROXY"
}

# ---------------------------------------------------------------------------
# validate_cert CERT_PATH
# Assert the certificate file exists; exit 1 if not.
# ---------------------------------------------------------------------------
validate_cert() {
  local cert_path="$1"
  if [[ -z "$cert_path" ]]; then
    return 1
  fi

  if [[ ! -f "$cert_path" ]]; then
    echo "Certificate file does not exist: $cert_path" >&2
    exit 1
  fi
}

# ---------------------------------------------------------------------------
# configure_cert CERT_PATH
# Validate and persist SSL_CERT_FILE.
# ---------------------------------------------------------------------------
configure_cert() {
  local cert_path="$1"
  if [[ -z "$cert_path" ]]; then
    return
  fi

  validate_cert "$cert_path"
  upsert_export "SSL_CERT_FILE" "$cert_path"
  export SSL_CERT_FILE="$cert_path"
  echo "Configured SSL_CERT_FILE=$cert_path"
}

# ---------------------------------------------------------------------------
# parse_common_args "$@"
# Parse the shared --proxy, --cert, --skip-install, and -h/--help flags.
# Sets global variables: PROXY, CERTIFICATE_PATH, SKIP_INSTALL.
# Remaining (tool-specific) arguments are left in EXTRA_ARGS array.
# ---------------------------------------------------------------------------
PROXY=""
CERTIFICATE_PATH=""
SKIP_INSTALL=false
EXTRA_ARGS=()

parse_common_args() {
  PROXY=""
  CERTIFICATE_PATH=""
  SKIP_INSTALL=false
  EXTRA_ARGS=()

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --proxy)
        PROXY="$2"
        shift 2
        ;;
      --cert)
        CERTIFICATE_PATH="$2"
        shift 2
        ;;
      --skip-install)
        SKIP_INSTALL=true
        shift
        ;;
      *)
        EXTRA_ARGS+=("$1")
        shift
        ;;
    esac
  done
}
