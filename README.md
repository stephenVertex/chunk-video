# chunk-video

Tools for extracting and analyzing video frames at regular intervals.

## Tools Included

### chunk-video

Extracts screenshots from a video at regular intervals using ffmpeg.

**Usage:**
```bash
chunk-video --file video.mp4 --interval 5
```

**Options:**
- `--file, -f` - Input video file (required)
- `--interval, -i` - Interval in seconds between screenshots (required)
- `--output-dir, -o` - Base output directory (default: `output`)

**Output:**
Screenshots are saved to `output/{video_name}/` with filenames in the format:
```
{video_name}_img_{HHMMSS-start}-{HHMMSS-end}.png
```

### analyze_screen_relevance.py

Uses Google Gemini AI to analyze extracted screenshots alongside transcript data (SRT) to determine when a split-screen layout should show browser content vs. just the speaker.

This is useful for podcast editing where the visual layout changes between showing just the speaker and a split-screen with browser content.

**Configuration:** Edit the script to set paths and parameters:
- `IMAGE_DIR` - Directory containing extracted frames
- `SRT_PATH` - Path to subtitle/transcript file
- `OUTPUT_FILE` - Where to save analysis results
- `START_HHMMSS` / `END_HHMMSS` - Time range to analyze
- `INTERVAL_SEC` - Interval between frames (should match chunk-video interval)
- `BATCH_SIZE_SEC` - How many seconds to process per API call

**Requirements:**
- `GOOGLE_API_KEY_AICOE` environment variable must be set

## Installation

```bash
./install.sh
```

This creates a symlink in `~/.local/bin/`. Ensure that directory is in your PATH.

## Dependencies

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (Python package manager)
- ffmpeg/ffprobe (for video processing)
- Google Generative AI API access (for analyze_screen_relevance.py)

## License

MIT
