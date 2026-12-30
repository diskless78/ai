#!/usr/bin/env bash
# Build the chat image on the build host and push it to Harbor.
#
# Usage: scripts/build_push.sh [version]      (default 0.1.0)
#
# Uses REGISTRY_USER and REGISTRY_PASSWORD from .env if set; otherwise the
# Docker login already stored on the build host.
set -euo pipefail

VERSION="${1:-0.1.0}"
BUILD_HOST="${BUILD_HOST:-adm-thanhdc@10.250.80.10}"
REGISTRY="harbor.centralretail.com.vn"
IMAGE="$REGISTRY/marcus.duong/historical-chatbot:$VERSION"

cd "$(dirname "$0")/.."
env_value() { { grep -E "^$1=" .env 2>/dev/null || true; } | head -1 | cut -d= -f2-; }
USER_NAME="$(env_value REGISTRY_USER)"
PASSWORD="$(env_value REGISTRY_PASSWORD)"

REMOTE_DIR="$(ssh "$BUILD_HOST" mktemp -d)"
trap 'ssh "$BUILD_HOST" "rm -rf \"$REMOTE_DIR\""' EXIT

# Send only what the image needs, so secrets never leave this machine
COPYFILE_DISABLE=1 tar --exclude __pycache__ -cf - Dockerfile .dockerignore requirements.txt src data/sources.yaml |
    ssh "$BUILD_HOST" "tar -xf - -C '$REMOTE_DIR'"

ssh "$BUILD_HOST" "docker build -t '$IMAGE' '$REMOTE_DIR'"

if [[ -n "$USER_NAME" && -n "$PASSWORD" ]]; then
    # A throwaway config, so the host's own login is not overwritten
    printf '%s' "$PASSWORD" | ssh "$BUILD_HOST" \
        "DOCKER_CONFIG='$REMOTE_DIR/.docker' docker login -u '$USER_NAME' --password-stdin $REGISTRY &&
         DOCKER_CONFIG='$REMOTE_DIR/.docker' docker push '$IMAGE'"
else
    ssh "$BUILD_HOST" "docker push '$IMAGE'"
fi
echo "Pushed $IMAGE"
