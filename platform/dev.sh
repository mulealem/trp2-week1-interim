#!/usr/bin/env bash
# Run Pi inside the pinned dev container.
#
# Pi is never run on the host: it has no permission prompts and plugins run
# with full access. This wrapper is the only supported way to run it by hand.
#
# Usage:
#   platform/dev.sh [pi arguments...]
#     e.g. platform/dev.sh --print --mode json "say hello"
#
# Environment:
#   TRP_KEYS_FILE   optional .env file with provider keys (default
#                   /root/.config/trp/secrets.env). Passed to the container
#                   only if it exists. Keys are never written into the repo.
#   TRP_WORK        host directory mounted as /work (default: a scratch dir
#                   under .tools/scratch/work)
#   TRP_PI_HOME     host directory mounted as the agent user's home, so Pi's
#                   sessions and settings survive between runs (default:
#                   .tools/scratch/pi-home)
#   TRP_EXTRA_ARGS  extra arguments for `docker run`, e.g. "--memory 6g"
#   TRP_MEMORY      memory limit for the container (default 4g)
#   TRP_CPUS        CPU limit for the container (default 2)
set -euo pipefail

TRP_ROOT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
IMAGE="${TRP_PI_IMAGE:-trp/pi-dev:1.8.0}"
KEYS_FILE="${TRP_KEYS_FILE:-/root/.config/trp/secrets.env}"
WORK="${TRP_WORK:-$TRP_ROOT/.tools/scratch/work}"
PI_HOME="${TRP_PI_HOME:-$TRP_ROOT/.tools/scratch/pi-home}"

mkdir -p "$WORK" "$PI_HOME"

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  echo "Building $IMAGE ..." >&2
  docker build -f "$TRP_ROOT/platform/Dockerfile.dev" -t "$IMAGE" "$TRP_ROOT/platform" >&2
fi

# The host directories must be writable by uid 1001 inside the container.
chown -R 1001:1001 "$WORK" "$PI_HOME" 2>/dev/null || true

args=(
  --rm
  --name "trp-pi-dev-$$"
  --memory "${TRP_MEMORY:-4g}"
  --cpus "${TRP_CPUS:-2}"
  --network "${TRP_NETWORK:-default}"
  -v "$WORK:/work"
  -v "$PI_HOME:/home/agent"
  -w /work
)
if [ -f "$KEYS_FILE" ]; then
  args+=(--env-file "$KEYS_FILE")
else
  echo "dev.sh: no keys file at $KEYS_FILE; running without provider keys" >&2
fi
# shellcheck disable=SC2206
[ -n "${TRP_EXTRA_ARGS:-}" ] && args+=($TRP_EXTRA_ARGS)

exec docker run "${args[@]}" "$IMAGE" "$@"
