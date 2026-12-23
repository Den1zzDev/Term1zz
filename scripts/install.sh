#!/bin/sh
set -eu

# Term1zz v0.3.0 — one-line installer (works locally or piped via curl | sh).
# Installs the binary to ~/.local/bin/term1zz and dotfiles to ~/.local/share/term1zz/dotfiles.
# Does NOT modify existing files in ~/.config.

REPO="Den1zzDev/Term1zz"
INSTALL_DIR="${HOME}/.local/share/term1zz"
BIN_DIR="${HOME}/.local/bin"
TARGET_BIN="${BIN_DIR}/term1zz"

NO_RUN=0
PASS_ARGS=""
for arg in "$@"; do
    if [ "${arg}" = "--no-run" ]; then
        NO_RUN=1
    else
        PASS_ARGS="${PASS_ARGS} $(printf '%s' "${arg}")"
    fi
done

detect_os() {
    case "$(uname -s)" in
        Linux) printf "linux" ;;
        Darwin) printf "darwin" ;;
        *) printf "Unsupported OS: %s\n" "$(uname -s)" >&2; exit 1 ;;
    esac
}

detect_arch() {
    case "$(uname -m)" in
        x86_64|amd64) printf "amd64" ;;
        aarch64|arm64) printf "arm64" ;;
        *) printf "Unsupported arch: %s\n" "$(uname -m)" >&2; exit 1 ;;
    esac
}

fetch() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL "$1" -o "$2"
    elif command -v wget >/dev/null 2>&1; then
        wget -qO "$2" "$1"
    else
        printf "Need curl or wget.\n" >&2
        exit 1
    fi
}

SCRIPT_DIR=""
ROOT_DIR=""
if [ -n "${0:-}" ] && [ -f "$0" ]; then
    SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
    ROOT_DIR="$(CDPATH='' cd -- "${SCRIPT_DIR}/.." && pwd)"
fi

mkdir -p "${BIN_DIR}" "${INSTALL_DIR}/dotfiles"

TMP_DIR=""
cleanup() {
    if [ -n "${TMP_DIR}" ] && [ -d "${TMP_DIR}" ]; then
        rm -rf "${TMP_DIR}"
    fi
}
trap cleanup EXIT INT TERM

if [ -n "${ROOT_DIR}" ] && [ -x "${ROOT_DIR}/term1zz" ]; then
    cp -f "${ROOT_DIR}/term1zz" "${TARGET_BIN}"
    chmod +x "${TARGET_BIN}"
    if [ -d "${ROOT_DIR}/dotfiles" ]; then
        cp -R "${ROOT_DIR}/dotfiles"/. "${INSTALL_DIR}/dotfiles/"
    fi
elif [ -n "${ROOT_DIR}" ] && [ -f "${ROOT_DIR}/workspace.blood" ] && command -v blood >/dev/null 2>&1; then
    (cd "${ROOT_DIR}" && blood build term1zz.main -o "${TARGET_BIN}")
    if [ -d "${ROOT_DIR}/dotfiles" ]; then
        cp -R "${ROOT_DIR}/dotfiles"/. "${INSTALL_DIR}/dotfiles/"
    fi
else
    OS="$(detect_os)"
    ARCH="$(detect_arch)"
    TMP_DIR="$(mktemp -d)"
    REL_URL="https://github.com/${REPO}/releases/latest/download/term1zz-${OS}-${ARCH}.tar.gz"
    if fetch "${REL_URL}" "${TMP_DIR}/release.tar.gz" 2>/dev/null; then
        tar -xzf "${TMP_DIR}/release.tar.gz" -C "${TMP_DIR}"
        cp -f "${TMP_DIR}/term1zz" "${TARGET_BIN}"
        chmod +x "${TARGET_BIN}"
        if [ -d "${TMP_DIR}/dotfiles" ]; then
            cp -R "${TMP_DIR}/dotfiles"/. "${INSTALL_DIR}/dotfiles/"
        fi
    else
        SRC_URL="https://github.com/${REPO}/archive/refs/heads/main.tar.gz"
        fetch "${SRC_URL}" "${TMP_DIR}/src.tar.gz"
        mkdir -p "${TMP_DIR}/src"
        tar -xzf "${TMP_DIR}/src.tar.gz" -C "${TMP_DIR}/src" --strip-components=1
        if [ -d "${TMP_DIR}/src/dotfiles" ]; then
            cp -R "${TMP_DIR}/src/dotfiles"/. "${INSTALL_DIR}/dotfiles/"
        fi
        if [ -f "${TMP_DIR}/src/workspace.blood" ] && command -v blood >/dev/null 2>&1; then
            (cd "${TMP_DIR}/src" && blood build term1zz.main -o "${TARGET_BIN}")
        else
            printf "No prebuilt release for %s/%s and 'blood' is not on PATH.\n" "${OS}" "${ARCH}" >&2
            exit 1
        fi
    fi
fi

printf "Installed %s\n" "${TARGET_BIN}"
case ":${PATH}:" in
    *:"${BIN_DIR}":*) ;;
    *) printf "Add %s to PATH to run 'term1zz' from anywhere.\n" "${BIN_DIR}" ;;
esac

if [ "${NO_RUN}" -eq 1 ]; then
    printf "Run: term1zz\n"
    exit 0
fi

if [ -t 0 ]; then
    # shellcheck disable=SC2086
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" ${PASS_ARGS}
elif (exec < /dev/tty) 2>/dev/null; then
    # shellcheck disable=SC2086
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" ${PASS_ARGS} < /dev/tty
else
    # shellcheck disable=SC2086
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" ${PASS_ARGS}
fi
