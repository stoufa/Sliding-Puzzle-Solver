#!/usr/bin/env python3
"""
generate_sliding_puzzle_board.py

Usage:
    python generate_sliding_puzzle_board.py --size 4
    python generate_sliding_puzzle_board.py --width 5 --height 3

This script creates a text file representing an empty sliding puzzle grid.
Each cell initially contains a dot '.' which the user can later replace with numbers.

Examples:
    python generate_sliding_puzzle_board.py --size 4
        -> generates a 4x4 board (16 tiles total)
    python generate_sliding_puzzle_board.py --width 5 --height 3
        -> generates a 5x3 board (15 tiles total)
"""

import argparse
from datetime import datetime
from pathlib import Path
import sys


def positive_int(value: str) -> int:
    """Helper for validating positive integers."""
    try:
        iv = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid int value: '{value}'")
    if iv <= 0:
        raise argparse.ArgumentTypeError(f"value must be > 0: {iv}")
    return iv


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate an empty sliding puzzle board file.",
        add_help=False
    )

    parser.add_argument("--help", action="help", help="show this help message and exit")
    parser.add_argument("-s", "--size", type=positive_int,
                        help="square board size (e.g., 4 for 4x4 board)")
    parser.add_argument("-w", "--width", type=positive_int,
                        help="board width (columns)")
    parser.add_argument("-h", "--height", type=positive_int,
                        help="board height (rows)")

    args = parser.parse_args()

    # Handle size parameter or width/height combo
    if args.size:
        width = height = args.size
    elif args.width and args.height:
        width, height = args.width, args.height
    else:
        print("Error: must specify either --size N or both --width and --height.", file=sys.stderr)
        return 1

    # Filename with timestamp
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/sliding_puzzle_{width}x{height}_{now}.txt"
    outpath = Path(filename)

    try:
        with outpath.open("w", encoding="utf-8") as f:
            for _ in range(height):
                f.write((".\t" * width) + "\n")
            f.write("\n")
        print(f"Wrote sliding puzzle template to {outpath} ({width}x{height})")
    except OSError as e:
        print(f"Failed to write file {outpath}: {e}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

