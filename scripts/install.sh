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
ARG_COUNT=$#
ARG_IDX=0
while [ "${ARG_IDX}" -lt "${ARG_COUNT}" ]; do
    arg="$1"
    shift
    if [ "${arg}" = "--no-run" ]; then
        NO_RUN=1
    else
        set -- "$@" "${arg}"
    fi
    ARG_IDX=$((ARG_IDX + 1))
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

verify_sha256() {
    sums_file="$1"
    archive_name="$2"
    archive_dir="$3"
    (
        cd -- "${archive_dir}" || exit 1
        grep "  ${archive_name}\$" "${sums_file}" > archive.sha256 || {
            printf "Missing checksum entry for %s\n" "${archive_name}" >&2
            exit 1
        }
        if command -v sha256sum >/dev/null 2>&1; then
            sha256sum -c archive.sha256
        elif command -v shasum >/dev/null 2>&1; then
            shasum -a 256 -c archive.sha256
        else
            printf "Need sha256sum or shasum to verify release integrity.\n" >&2
            exit 1
        fi
    )
}

replace_dotfiles() {
    src_dir="$1"
    dst_dir="${INSTALL_DIR}/dotfiles"
    tmp_dst="${INSTALL_DIR}/dotfiles.new.$$"
    old_dst="${INSTALL_DIR}/dotfiles.old.$$"
    rm -rf "${tmp_dst}" "${old_dst}"
    mkdir -p "${tmp_dst}"
    cp -R "${src_dir}"/. "${tmp_dst}/"
    if [ -d "${dst_dir}" ]; then
        mv "${dst_dir}" "${old_dst}"
    fi
    if mv "${tmp_dst}" "${dst_dir}"; then
        rm -rf "${old_dst}"
    else
        if [ -d "${old_dst}" ]; then
            mv "${old_dst}" "${dst_dir}"
        fi
        rm -rf "${tmp_dst}"
        return 1
    fi
}

SCRIPT_DIR=""
ROOT_DIR=""
if [ -n "${0:-}" ] && [ -f "$0" ]; then
    SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
    ROOT_DIR="$(CDPATH='' cd -- "${SCRIPT_DIR}/.." && pwd)"
fi

mkdir -p "${BIN_DIR}" "${INSTALL_DIR}"

TMP_DIR=""
cleanup() {
    if [ -n "${TMP_DIR}" ] && [ -d "${TMP_DIR}" ]; then
        rm -rf "${TMP_DIR}"
        TMP_DIR=""
    fi
}
trap cleanup EXIT
trap 'cleanup; exit 130' INT
trap 'cleanup; exit 143' TERM

if [ -n "${ROOT_DIR}" ] && [ -x "${ROOT_DIR}/term1zz" ]; then
    cp -f "${ROOT_DIR}/term1zz" "${TARGET_BIN}"
    chmod +x "${TARGET_BIN}"
    if [ -d "${ROOT_DIR}/dotfiles" ]; then
        replace_dotfiles "${ROOT_DIR}/dotfiles"
    fi
elif [ -n "${ROOT_DIR}" ] && [ -f "${ROOT_DIR}/workspace.blood" ] && command -v blood >/dev/null 2>&1; then
    (cd "${ROOT_DIR}" && blood build term1zz.main -o "${TARGET_BIN}")
    if [ -d "${ROOT_DIR}/dotfiles" ]; then
        replace_dotfiles "${ROOT_DIR}/dotfiles"
    fi
else
    OS="$(detect_os)"
    ARCH="$(detect_arch)"
    TMP_DIR="$(mktemp -d)"
    ARCHIVE_NAME="term1zz-${OS}-${ARCH}.tar.gz"
    REL_BASE="https://github.com/${REPO}/releases/latest/download"
    if fetch "${REL_BASE}/${ARCHIVE_NAME}" "${TMP_DIR}/${ARCHIVE_NAME}" 2>/dev/null; then
        if ! fetch "${REL_BASE}/SHA256SUMS.txt" "${TMP_DIR}/SHA256SUMS.txt"; then
            printf "Refusing to install unverified archive: could not fetch SHA256SUMS.txt.\n" >&2
            exit 1
        fi
        verify_sha256 "${TMP_DIR}/SHA256SUMS.txt" "${ARCHIVE_NAME}" "${TMP_DIR}"
        tar -xzf "${TMP_DIR}/${ARCHIVE_NAME}" -C "${TMP_DIR}"
        cp -f "${TMP_DIR}/term1zz" "${TARGET_BIN}"
        chmod +x "${TARGET_BIN}"
        if [ -d "${TMP_DIR}/dotfiles" ]; then
            replace_dotfiles "${TMP_DIR}/dotfiles"
        fi
    elif command -v blood >/dev/null 2>&1; then
        SRC_URL="https://github.com/${REPO}/archive/refs/heads/main.tar.gz"
        fetch "${SRC_URL}" "${TMP_DIR}/src.tar.gz"
        mkdir -p "${TMP_DIR}/src"
        tar -xzf "${TMP_DIR}/src.tar.gz" -C "${TMP_DIR}/src" --strip-components=1
        if [ -d "${TMP_DIR}/src/dotfiles" ]; then
            replace_dotfiles "${TMP_DIR}/src/dotfiles"
        fi
        (cd "${TMP_DIR}/src" && blood build term1zz.main -o "${TARGET_BIN}")
    else
        printf "No prebuilt release for %s/%s and 'blood' is not on PATH.\n" "${OS}" "${ARCH}" >&2
        exit 1
    fi
fi

cleanup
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
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" "$@"
elif (exec < /dev/tty) 2>/dev/null; then
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" "$@" < /dev/tty
else
    exec "${TARGET_BIN}" --dotfiles-dir "${INSTALL_DIR}/dotfiles" "$@"
fi
