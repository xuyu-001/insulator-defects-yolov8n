#!/usr/bin/env bash
# Download a published release, verify it, and run its installer.
set -Eeuo pipefail

REPOSITORY=https://git.xuyu001.work:8003/xuyu/insulator-inspection
VERSION=v1.0.1
INSTALL_ARGS=()
fail() { echo "ERROR: $*" >&2; exit 1; }
while (($#)); do
    case "$1" in
        --version)
            (($# >= 2)) || fail "Missing release version"
            VERSION="$2"; shift 2 ;;
        -h|--help)
            echo "Usage: bootstrap.sh [--version v1.0.1] [--check] [--host 0.0.0.0] [--port 9100] [--app-dir /opt/NAME] [--service NAME]"
            echo "Downloads and verifies the release before invoking deploy/linux.sh."
            exit 0 ;;
        --check) INSTALL_ARGS+=("$1"); shift ;;
        --host|--port|--app-dir|--service)
            (($# >= 2)) || fail "Missing value for $1"
            INSTALL_ARGS+=("$1" "$2"); shift 2 ;;
        *) fail "Unknown option: $1" ;;
    esac
done
[[ "$VERSION" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "Use a release version such as v1.0.1"
for command_name in curl tar sha256sum awk mktemp; do
    command -v "$command_name" >/dev/null || fail "Required command not found: $command_name"
done
CHECK_ONLY=0
for argument in "${INSTALL_ARGS[@]}"; do
    [[ "$argument" != --check ]] || CHECK_ONLY=1
done
((EUID == 0 || CHECK_ONLY)) || fail "Run with sudo bash, or use --check"

WORK_DIR="$(mktemp -d /tmp/insulator-bootstrap.XXXXXXXX)"
cleanup() {
    # Delete only this mktemp-created download directory.
    if [[ "$WORK_DIR" == /tmp/insulator-bootstrap.* && -d "$WORK_DIR" && ! -L "$WORK_DIR" ]]; then
        rm -rf -- "$WORK_DIR"
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
download() {
    curl --fail --location --silent --show-error --retry 3 --connect-timeout 15 --max-time 600 \
        --proto '=https' --proto-redir '=https' "$1" --output "$2"
}
echo "Downloading $VERSION from $REPOSITORY"
download "$REPOSITORY/releases/download/$VERSION/release-archives.sha256" "$WORK_DIR/checksums"
ARCHIVE="insulator-inspection-$VERSION.tar.gz"
EXPECTED="$(awk -v name="$ARCHIVE" '$2 == name {print $1}' "$WORK_DIR/checksums")"
[[ "$EXPECTED" =~ ^[0-9a-f]{64}$ ]] || fail "Missing or ambiguous release archive checksum"
download "$REPOSITORY/archive/$VERSION.tar.gz" "$WORK_DIR/source.tar.gz"
printf '%s  %s\n' "$EXPECTED" "$WORK_DIR/source.tar.gz" | sha256sum --check -

mkdir "$WORK_DIR/source"
tar --extract --gzip --file "$WORK_DIR/source.tar.gz" --directory "$WORK_DIR/source" \
    --strip-components=1 --no-same-owner --no-same-permissions
[[ -f "$WORK_DIR/source/deploy/linux.sh" ]] || fail "The release has no Linux installer"
echo "Archive verified. Running the release installer."
bash "$WORK_DIR/source/deploy/linux.sh" "${INSTALL_ARGS[@]}"
