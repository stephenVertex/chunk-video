#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/bin"

mkdir -p "$INSTALL_DIR"

ln -sf "${SCRIPT_DIR}/chunk-video" "${INSTALL_DIR}/chunk-video"

echo "Installed chunk-video to ${INSTALL_DIR}/chunk-video"
echo "Make sure ${INSTALL_DIR} is in your PATH"
