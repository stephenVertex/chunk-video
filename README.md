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

**Usage:**
```bash
./analyze_screen_relevance.py \
    --image-dir /path/to/images \
    --srt /path/to/transcript.srt \
    --prefix video_name \
    --end 011800
```

**Options:**
- `--image-dir, -d` - Directory containing extracted frame images (required)
- `--srt, -s` - Path to SRT subtitle/transcript file (required)
- `--prefix, -p` - Image filename prefix, e.g., `video_name` for `video_name_img_HHMMSS-HHMMSS.png` (required)
- `--end` - End time in HHMMSS format (required)
- `--output, -o` - Output file for analysis results (default: `screen_relevance_analysis.txt`)
- `--start` - Start time in HHMMSS format (default: `000000`)
- `--interval` - Interval in seconds between frames (default: `5`)
- `--batch-size` - Batch size in seconds for API calls (default: `120`)
- `--model` - Gemini model ID to use (default: `gemini-2.5-flash`)
- `--api-key-env` - Environment variable name for Google API key (default: `GOOGLE_API_KEY_AICOE`)

**Requirements:**
- `GOOGLE_API_KEY_AICOE` environment variable must be set (or use `--api-key-env` to specify a different env var)

### Example Wrapper Scripts

- `analyze-dan-moore.sh` - Wrapper script with pre-configured paths for Dan Moore AIFS episode analysis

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
