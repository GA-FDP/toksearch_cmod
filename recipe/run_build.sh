#!/bin/bash
set -euo pipefail

# Plain python3 (3.11+ for tomllib): versioneer needs only git, and the pixi
# dev environment is linux-64 only, so `pixi run` cannot work on macOS.
export PKG_VERSION=$(python3 ../print_version.py)

echo "Building version: ${PKG_VERSION}"

OUTPUT_DIR="${1:-${HOME}/outdir}"
mkdir -p "${OUTPUT_DIR}"

CHANNEL_FLAGS="-c ga-fdp -c conda-forge"
if [ -n "${EXTRA_CHANNEL:-}" ]; then
    CHANNEL_FLAGS="-c ${EXTRA_CHANNEL} ${CHANNEL_FLAGS}"
fi

rattler-build build \
  ${CHANNEL_FLAGS} \
  --channel-priority=disabled \
  --output-dir "${OUTPUT_DIR}"
