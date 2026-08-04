#!/usr/bin/env python3
"""
Data Count
----------
A terminal-based ASCII application (Python) that counts the amount of
data (images, videos, audios, folders) inside a main folder and all
of its sub-folders.

Color scheme:
    - text        : white
    - background  : black
    - lines/frame : white

Usage:
    python3 data_count.py
    (then paste the path of the folder you want to analyze)
"""

import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# ANSI COLOR / STYLE SETUP  (white text on black background, white lines)
# ---------------------------------------------------------------------------

RESET = "\x1b[0m"
BG_BLACK = "\x1b[40m"
FG_WHITE = "\x1b[97m"
BOLD = "\x1b[1m"

STYLE = f"{BG_BLACK}{FG_WHITE}"


def enable_ansi_on_windows():
    """Make sure ANSI escape codes work on Windows terminals too."""
    if os.name == "nt":
        os.system("")  # enables ANSI escape processing on modern Windows terminals


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


# ---------------------------------------------------------------------------
# FILE EXTENSION CATEGORIES
# ---------------------------------------------------------------------------

IMAGE_EXT = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif",
    ".webp", ".svg", ".heic", ".heif", ".ico", ".raw", ".psd",
}

VIDEO_EXT = {
    ".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm",
    ".m4v", ".mpg", ".mpeg", ".3gp", ".ts", ".vob",
}

AUDIO_EXT = {
    ".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma",
    ".aiff", ".alac", ".opus", ".mid", ".midi",
}


# ---------------------------------------------------------------------------
# ASCII UI HELPERS
# ---------------------------------------------------------------------------

WIDTH = 62


def line(char="-"):
    print(STYLE + "+" + (char * (WIDTH - 2)) + "+" + RESET)


def blank():
    print(STYLE + "|" + (" " * (WIDTH - 2)) + "|" + RESET)


def text_row(content, center=False, bold=False):
    inner_width = WIDTH - 4
    if len(content) > inner_width:
        content = content[: inner_width - 3] + "..."
    if center:
        content = content.center(inner_width)
    else:
        content = content.ljust(inner_width)
    style = STYLE + (BOLD if bold else "")
    print(f"{style}| {content} |{RESET}")


def print_banner():
    clear_screen()
    line("=")
    text_row("", center=True)
    text_row("D A T A   C O U N T", center=True, bold=True)
    text_row("ASCII terminal tool - file & folder counter", center=True)
    text_row("", center=True)
    line("=")


def print_footer():
    line("-")


# ---------------------------------------------------------------------------
# CORE LOGIC
# ---------------------------------------------------------------------------

def classify(extension):
    ext = extension.lower()
    if ext in IMAGE_EXT:
        return "images"
    if ext in VIDEO_EXT:
        return "videos"
    if ext in AUDIO_EXT:
        return "audios"
    return "other"


def scan_folder(root_path):
    """
    Walk the folder tree and count images, videos, audios, folders
    and total files.
    Returns a dict with the counters.
    """
    counts = {
        "images": 0,
        "videos": 0,
        "audios": 0,
        "other": 0,
        "folders": 0,
        "total": 0,
    }

    for current_root, dirs, files in os.walk(root_path):
        counts["folders"] += len(dirs)

        for filename in files:
            ext = Path(filename).suffix
            category = classify(ext)
            counts[category] += 1
            counts["total"] += 1

    return counts


def format_number(n):
    return f"{n:,}".replace(",", ".")


def print_results(root_path, counts):
    line("=")
    text_row("RESULTS", center=True, bold=True)
    line("-")
    text_row(f"Folder analyzed:")
    text_row(f"{root_path}")
    line("-")
    text_row(f"Images  : {format_number(counts['images'])}")
    text_row(f"Videos  : {format_number(counts['videos'])}")
    text_row(f"Audios  : {format_number(counts['audios'])}")
    text_row(f"Other   : {format_number(counts['other'])}")
    line("-")
    text_row(f"Folders : {format_number(counts['folders'])}")
    text_row(f"Total   : {format_number(counts['total'])}", bold=True)
    line("=")


# ---------------------------------------------------------------------------
# MAIN LOOP
# ---------------------------------------------------------------------------

def prompt_path():
    print()
    print(STYLE + "Paste the path of the main folder to analyze:" + RESET)
    print(STYLE + "(or type 'q' to quit)" + RESET)
    print(STYLE + "> " + RESET, end="")
    return input().strip().strip('"').strip("'")


def main():
    enable_ansi_on_windows()

    while True:
        print_banner()
        user_input = prompt_path()

        if user_input.lower() in ("q", "quit", "exit"):
            clear_screen()
            print(STYLE + "Goodbye!" + RESET)
            break

        target = Path(user_input).expanduser()

        if not target.exists() or not target.is_dir():
            print()
            print(STYLE + f"[!] Path not found or not a folder: {user_input}" + RESET)
            input(STYLE + "\nPress ENTER to try again..." + RESET)
            continue

        print()
        print(STYLE + "Scanning, please wait..." + RESET)
        counts = scan_folder(target)

        print_banner()
        print_results(str(target), counts)

        print()
        print(STYLE + "Press ENTER to analyze another folder, or 'q' to quit." + RESET)
        again = input(STYLE + "> " + RESET).strip().lower()
        if again in ("q", "quit", "exit"):
            clear_screen()
            print(STYLE + "Goodbye!" + RESET)
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(RESET)
        print("\nInterrupted. Goodbye!")
        sys.exit(0)
