#!/usr/bin/env python3
"""
Download the predefined sample video from YouTube for the app's "Sample video" option.
Saves to sample_videos/sample.mp4 (relative to project root).
Requires: yt-dlp (pip install yt-dlp), ffmpeg recommended for some videos.
"""

import os
import sys

SAMPLE_URL = "https://www.youtube.com/watch?v=8nwftLi167E"
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "sample_videos")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "sample.%(ext)s")


def main():
    try:
        import yt_dlp
    except ImportError:
        print("Error: yt-dlp is required. Run: pip install yt-dlp", file=sys.stderr)
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_template = os.path.join(OUTPUT_DIR, "sample.%(ext)s")

    opts = {
        "format": "best[ext=mp4]/best[ext=webm]/best",
        "outtmpl": out_template,
        "noplaylist": True,
        "no_warnings": True,
        "merge_output_format": "mp4",
        "postprocessor_args": ["-y"],
        "extractor_args": {
            "youtube": {
                "player_client": ["android", "web"],
                "player_skip": ["configs"],
            }
        },
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-us,en;q=0.5",
        },
    }

    print(f"Downloading sample video from {SAMPLE_URL}")
    print(f"Output directory: {OUTPUT_DIR}")
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([SAMPLE_URL])
    print("Done. Use the 'Sample video' option in the app to load it.")


if __name__ == "__main__":
    main()
