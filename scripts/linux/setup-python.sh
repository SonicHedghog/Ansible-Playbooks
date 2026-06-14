#!/usr/bin/env bash
set -euo pipefail

# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

UV_REGISTRY="https://pypi.org/simple"

print_help() {
  cat <<'EOF'
Usage: ./setup-python.sh [options]

Options:
  --registry <url>      Base package index URL for uv (default: https://pypi.org/simple)
  --proxy <url>         Proxy URL for HTTP/HTTPS requests
  --cert <path>         Path to a CA certificate bundle file
  --skip-install        Skip uv installation and only configure environment
  -h, --help            Show this help message
EOF
}

# Parse arguments: extract --registry and -h/--help locally, delegate the rest.
ARGS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --registry)
      UV_REGISTRY="$2"
      shift 2
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    *)
      ARGS+=("$1")
      shift
      ;;
  esac
done

parse_common_args "${ARGS[@]+"${ARGS[@]}"}"

echo "Starting Python tooling setup (uv)..."

if [[ "$SKIP_INSTALL" == "false" ]] && ! command -v uv >/dev/null 2>&1; then
  echo "uv is not installed. Attempting installation..."

  if command -v curl >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
  else
    echo "curl is required to install uv automatically." >&2
    exit 1
  fi
fi

if ! command -v uv >/dev/null 2>&1; then
  if [[ -x "$HOME/.local/bin/uv" ]]; then
    export PATH="$HOME/.local/bin:$PATH"
  else
    echo "uv is not available in PATH after install." >&2
    exit 1
  fi
fi

if [[ -n "$UV_REGISTRY" ]]; then
  upsert_export "UV_INDEX_URL" "$UV_REGISTRY"
  export UV_INDEX_URL="$UV_REGISTRY"
  echo "Configured UV_INDEX_URL=$UV_REGISTRY"
fi

configure_proxy "$PROXY"
configure_cert "$CERTIFICATE_PATH"

echo "Done. Open a new shell or run: source ~/.profile"
