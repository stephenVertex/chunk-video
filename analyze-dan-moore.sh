#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"${SCRIPT_DIR}/analyze_screen_relevance.py" \
    --image-dir "/Volumes/Extreme SSD/dan-moore/outputs/images/dan-moore-AIFS-episode_1/" \
    --srt "/Volumes/Extreme SSD/dan-moore/outputs/Dan Moore AIFS Show.srt" \
    --prefix "dan-moore-AIFS-episode_1" \
    --end "011800" \
    --model "gemini-2.5-flash" \
    "$@"
