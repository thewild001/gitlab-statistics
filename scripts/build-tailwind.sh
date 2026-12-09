#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TAILWIND_VERSION="${TAILWIND_VERSION:-4.3.5}"
INPUT_FILE="${ROOT_DIR}/frontend/tailwind.css"
OUTPUT_FILE="${ROOT_DIR}/apps/core/static/core/css/tailwind.min.css"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT

if [[ -n "${TAILWIND_EXECUTABLE:-}" ]]; then
  CLI="${TAILWIND_EXECUTABLE}"
else
  if [[ -n "${TAILWIND_BINARY:-}" ]]; then
    BINARY="${TAILWIND_BINARY}"
  else
    OS="$(uname -s)"
    ARCH="$(uname -m)"
    case "${OS}/${ARCH}" in
      Linux/x86_64) BINARY="tailwindcss-linux-x64" ;;
      Linux/aarch64|Linux/arm64) BINARY="tailwindcss-linux-arm64" ;;
      Darwin/arm64) BINARY="tailwindcss-macos-arm64" ;;
      Darwin/x86_64) BINARY="tailwindcss-macos-x64" ;;
      MINGW*/x86_64|MSYS*/x86_64|CYGWIN*/x86_64) BINARY="tailwindcss-windows-x64.exe" ;;
      *) echo "Unsupported Tailwind CLI platform: ${OS}/${ARCH}" >&2; exit 1 ;;
    esac
  fi

  BASE_URL="https://github.com/tailwindlabs/tailwindcss/releases/download/v${TAILWIND_VERSION}"
  curl --fail --location --silent --show-error "${BASE_URL}/sha256sums.txt" -o "${TMP_DIR}/sha256sums.txt"
  curl --fail --location --silent --show-error "${BASE_URL}/${BINARY}" -o "${TMP_DIR}/${BINARY}"

  EXPECTED_SHA="$(awk -v binary="${BINARY}" 'index($0, binary) { for (i = 1; i <= NF; i++) { token = $i; gsub(/^[^[:xdigit:]]+|[^[:xdigit:]]+$/, "", token); if (length(token) == 64 && token ~ /^[[:xdigit:]]+$/) { print token; exit } } }' "${TMP_DIR}/sha256sums.txt")"
  if [[ -z "${EXPECTED_SHA}" ]]; then
    echo "No SHA-256 entry found for ${BINARY} in Tailwind v${TAILWIND_VERSION} release." >&2
    exit 1
  fi

  if command -v sha256sum >/dev/null 2>&1; then
    printf '%s  %s\n' "${EXPECTED_SHA}" "${TMP_DIR}/${BINARY}" | sha256sum --check --status
  else
    printf '%s  %s\n' "${EXPECTED_SHA}" "${TMP_DIR}/${BINARY}" | shasum --algorithm 256 --check --status
  fi

  chmod +x "${TMP_DIR}/${BINARY}"
  CLI="${TMP_DIR}/${BINARY}"
fi

mkdir -p "$(dirname "${OUTPUT_FILE}")"
"${CLI}" -i "${INPUT_FILE}" -o "${OUTPUT_FILE}" --minify
echo "Tailwind CSS v${TAILWIND_VERSION} built: ${OUTPUT_FILE}"
