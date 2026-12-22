#!/bin/sh
# Build the Linux x86-64 release in Docker.
# The disc stays on this machine. It is mounted read-only and is never copied
# into the image, dist/, or a GitHub release.
#
#   ./build-docker.sh
#   ./build-docker.sh "/path/to/your.cue"
#   ./build-docker.sh --publish "/path/to/your.cue"
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PUBLISH=0
DISC=""

for arg in "$@"; do
    case "$arg" in
        --publish) PUBLISH=1 ;;
        --help|-h)
            echo "usage: ./build-docker.sh [--publish] [cue]"
            exit 0
            ;;
        *)
            if [ -n "$DISC" ]; then
                echo "unexpected argument: $arg" >&2
                exit 1
            fi
            DISC=$arg
            ;;
    esac
done

if [ -z "$DISC" ]; then
    DISC="$ROOT/disc/J.League Jikkyou Winning Eleven 2001 (Japan).cue"
fi

if [ ! -f "$DISC" ]; then
    echo "disc cue not found: $DISC" >&2
    echo "Pass your own cue. The build does not download a disc." >&2
    exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
    echo "docker is required for the Linux build" >&2
    exit 1
fi

DISC_DIR=$(CDPATH= cd -- "$(dirname -- "$DISC")" && pwd)
DISC_NAME=$(basename -- "$DISC")
IMAGE=winning-eleven-2001-linux-builder

docker build --platform linux/amd64 \
    -f "$ROOT/packaging/docker/Dockerfile" \
    -t "$IMAGE" \
    "$ROOT/packaging/docker"

docker run --rm --platform linux/amd64 \
    -v "$ROOT:/work" \
    -v "$DISC_DIR:/disc:ro" \
    -w /work \
    -e "WE2001_DISC=/disc/$DISC_NAME" \
    "$IMAGE" \
    bash -lc '
        set -eu
        git config --global --add safe.directory /work
        python3 tools/release.py --disc "$WE2001_DISC"
    '

if [ "$PUBLISH" -eq 1 ]; then
    python3 "$ROOT/tools/release.py" --publish-only
fi
