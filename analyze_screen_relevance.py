#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#   "google-generativeai",
#   "srt",
# ]
# ///

"""
analyze_screen_relevance: Analyze video frames to determine when to show screen content.

Uses Google Gemini AI to analyze extracted screenshots alongside transcript data (SRT)
to determine when a split-screen layout should show browser content vs. just the speaker.

Usage:
    analyze_screen_relevance.py --image-dir /path/to/images --srt /path/to/file.srt --prefix video_name --end 011800
"""

import argparse
import os
import random
import time
from datetime import timedelta

import google.generativeai as genai
import srt

DEFAULT_INTERVAL_SEC = 5
DEFAULT_BATCH_SIZE_SEC = 120  # 2 minute batches
DEFAULT_MODEL_ID = "gemini-2.5-flash"


def hhmmss_to_seconds(hhmmss):
    h = int(hhmmss[0:2])
    m = int(hhmmss[2:4])
    s = int(hhmmss[4:6])
    return h * 3600 + m * 60 + s


def seconds_to_hhmmss(seconds):
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}{m:02d}{s:02d}"


def get_transcript_for_interval(subtitles, start_sec, end_sec):
    start_delta = timedelta(seconds=start_sec)
    end_delta = timedelta(seconds=end_sec)

    relevant_subs = [
        s.content for s in subtitles
        if (s.start < end_delta and s.end > start_delta)
    ]
    return " ".join(relevant_subs).replace("\n", " ")


def save_result(output_file, text):
    with open(output_file, "a") as f:
        f.write(text + "\n")
    print(text)


def process_batch(model, subtitles, batch_start, batch_end, full_context_transcript,
                  image_dir, prefix, interval_sec, output_file):
    uploaded_files = []
    prompt_parts = [
        "I am a video editor. I have a podcast where the visual layout changes: sometimes it's just a person, and sometimes it's a split screen with persons on the left and a web browser on the right.\n\n"
        "Here is the FULL TRANSCRIPT for context:\n"
        f"'''{full_context_transcript}'''\n\n"
        "Now, analyze the following 5-second intervals. Decide: 'Show Screen: Yes' if the speaker is specifically talking about the browser content, or 'Show Screen: No' if they are talking generally.\n\n"
        "Format the output strictly as:\n"
        "Interval HHMMSS-HHMMSS: Show Screen: [Yes/No] - [Brief Reason]"
    ]

    intervals_processed = False
    try:
        for current_sec in range(batch_start, batch_end, interval_sec):
            next_sec = current_sec + interval_sec
            curr_hhmmss = seconds_to_hhmmss(current_sec)
            next_hhmmss = seconds_to_hhmmss(next_sec)

            img_pattern = f"{prefix}_img_{curr_hhmmss}-{next_hhmmss}.png"
            img_path = os.path.join(image_dir, img_pattern)

            if not os.path.exists(img_path):
                continue

            intervals_processed = True
            transcript = get_transcript_for_interval(subtitles, current_sec, next_sec)

            print(f"  Uploading {curr_hhmmss}...")
            img_file = genai.upload_file(path=img_path, display_name=f"frame_{curr_hhmmss}")
            uploaded_files.append(img_file)

            prompt_parts.append(f"Interval {curr_hhmmss}-{next_hhmmss}:")
            prompt_parts.append(img_file)
            prompt_parts.append(f"Transcript: {transcript}\n")

        if not intervals_processed:
            print(f"  No images found for batch {seconds_to_hhmmss(batch_start)}-{seconds_to_hhmmss(batch_end)}, skipping analysis.")
            return

        print("  Waiting for processing...")
        for file in uploaded_files:
            while file.state.name == "PROCESSING":
                time.sleep(1)
                file = genai.get_file(file.name)

        print(f"  Requesting analysis for batch {seconds_to_hhmmss(batch_start)}-{seconds_to_hhmmss(batch_end)}...")
        response = model.generate_content(prompt_parts)

        # Save results to file
        header = f"\n--- Analysis Batch: {seconds_to_hhmmss(batch_start)} to {seconds_to_hhmmss(batch_end)} ---\n"
        save_result(output_file, header + response.text)

    finally:
        for file in uploaded_files:
            try:
                genai.delete_file(file.name)
            except:
                pass


def main():
    parser = argparse.ArgumentParser(
        description="Analyze video frames to determine when to show screen content"
    )
    parser.add_argument(
        "--image-dir", "-d",
        required=True,
        help="Directory containing extracted frame images"
    )
    parser.add_argument(
        "--srt", "-s",
        required=True,
        help="Path to SRT subtitle/transcript file"
    )
    parser.add_argument(
        "--prefix", "-p",
        required=True,
        help="Image filename prefix (e.g., 'video_name' for 'video_name_img_HHMMSS-HHMMSS.png')"
    )
    parser.add_argument(
        "--output", "-o",
        default="screen_relevance_analysis.txt",
        help="Output file for analysis results (default: screen_relevance_analysis.txt)"
    )
    parser.add_argument(
        "--start",
        default="000000",
        help="Start time in HHMMSS format (default: 000000)"
    )
    parser.add_argument(
        "--end",
        required=True,
        help="End time in HHMMSS format"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=DEFAULT_INTERVAL_SEC,
        help=f"Interval in seconds between frames (default: {DEFAULT_INTERVAL_SEC})"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE_SEC,
        help=f"Batch size in seconds for API calls (default: {DEFAULT_BATCH_SIZE_SEC})"
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL_ID,
        help=f"Gemini model ID to use (default: {DEFAULT_MODEL_ID})"
    )
    parser.add_argument(
        "--api-key-env",
        default="GOOGLE_API_KEY_AICOE",
        help="Environment variable name for Google API key (default: GOOGLE_API_KEY_AICOE)"
    )

    args = parser.parse_args()

    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        print(f"Please set {args.api_key_env}")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(args.model)

    # Initialize output file
    if not os.path.exists(args.output):
        with open(args.output, "w") as f:
            f.write("Screen Relevance Analysis\n=========================\n")

    with open(args.srt, 'r', encoding='utf-8') as f:
        subtitles = list(srt.parse(f.read()))

    start_total_sec = hhmmss_to_seconds(args.start)
    end_total_sec = hhmmss_to_seconds(args.end)

    full_transcript = get_transcript_for_interval(subtitles, start_total_sec, end_total_sec)

    print(f"Processing video {args.start} to {args.end} in {args.batch_size}s batches...")
    print(f"Output will be saved to: {os.path.abspath(args.output)}")

    for b_start in range(start_total_sec, end_total_sec, args.batch_size):
        b_end = min(b_start + args.batch_size, end_total_sec)
        print(f"\n--- Batch: {seconds_to_hhmmss(b_start)} to {seconds_to_hhmmss(b_end)} ---")

        process_batch(model, subtitles, b_start, b_end, full_transcript,
                      args.image_dir, args.prefix, args.interval, args.output)

        if b_end < end_total_sec:
            sleep_time = random.randint(10, 20)
            print(f"  Sleeping for {sleep_time} seconds...")
            time.sleep(sleep_time)


if __name__ == "__main__":
    main()
