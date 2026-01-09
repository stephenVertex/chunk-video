#!/usr/bin/env uv run
# /// script
# dependencies = [
#   "google-generativeai",
#   "srt",
# ]
# ///

import os
import srt
import google.generativeai as genai
from datetime import timedelta
import time
import random

# Configuration
IMAGE_DIR = "/Volumes/Extreme SSD/dan-moore/outputs/images/dan-moore-AIFS-episode_1/"
SRT_PATH = "/Volumes/Extreme SSD/dan-moore/outputs/Dan Moore AIFS Show.srt"
OUTPUT_FILE = "screen_relevance_analysis.txt"
START_HHMMSS = "000000"
END_HHMMSS = "011800" # Approx end based on SRT check (1h 17m 42s)
INTERVAL_SEC = 5
BATCH_SIZE_SEC = 120  # 2 minute batches
MODEL_ID = "gemini-3-flash-preview"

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

def save_result(text):
    with open(OUTPUT_FILE, "a") as f:
        f.write(text + "\n")
    print(text)

def process_batch(model, subtitles, batch_start, batch_end, full_context_transcript):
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
        for current_sec in range(batch_start, batch_end, INTERVAL_SEC):
            next_sec = current_sec + INTERVAL_SEC
            curr_hhmmss = seconds_to_hhmmss(current_sec)
            next_hhmmss = seconds_to_hhmmss(next_sec)
            
            img_pattern = f"dan-moore-AIFS-episode_1_img_{curr_hhmmss}-{next_hhmmss}.png"
            img_path = os.path.join(IMAGE_DIR, img_pattern)
            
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
        save_result(header + response.text)
        
    finally:
        for file in uploaded_files:
            try:
                genai.delete_file(file.name)
            except:
                pass

def main():
    api_key = os.environ.get("GOOGLE_API_KEY_AICOE")
    if not api_key:
        print("Please set GOOGLE_API_KEY_AICOE")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL_ID)

    # Initialize output file
    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w") as f:
            f.write("Screen Relevance Analysis\n=========================\n")

    with open(SRT_PATH, 'r', encoding='utf-8') as f:
        subtitles = list(srt.parse(f.read()))

    start_total_sec = hhmmss_to_seconds(START_HHMMSS)
    end_total_sec = hhmmss_to_seconds(END_HHMMSS)
    
    full_transcript = get_transcript_for_interval(subtitles, start_total_sec, end_total_sec)

    print(f"Processing full video {START_HHMMSS} to {END_HHMMSS} in {BATCH_SIZE_SEC}s batches...")
    print(f"Output will be saved to: {os.path.abspath(OUTPUT_FILE)}")

    for b_start in range(start_total_sec, end_total_sec, BATCH_SIZE_SEC):
        b_end = min(b_start + BATCH_SIZE_SEC, end_total_sec)
        print(f"\n--- Batch: {seconds_to_hhmmss(b_start)} to {seconds_to_hhmmss(b_end)} ---")
        
        process_batch(model, subtitles, b_start, b_end, full_transcript)
        
        if b_end < end_total_sec:
            sleep_time = random.randint(10, 20)
            print(f"  Sleeping for {sleep_time} seconds...")
            time.sleep(sleep_time)

if __name__ == "__main__":
    main()