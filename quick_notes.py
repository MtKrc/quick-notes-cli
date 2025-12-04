#!/usr/bin/env python3
"""
quick_notes.py

A tiny CLI tool to keep quick timestamped notes.

Commands:
    add "your note here"
    list [--limit N]
    search KEYWORD

Examples:
    python quick_notes.py add "Call dentist for appointment"
    python quick_notes.py list --limit 10
    python quick_notes.py search project
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List


# Default notes file in the user's home directory
DEFAULT_FILE = Path.home() / ".quick_notes.md"


@dataclass
class Note:
    timestamp: datetime
    text: str

    def to_markdown(self) -> str:
        ts = self.timestamp.strftime("%Y-%m-%d %H:%M")
        return f"- [{ts}] {self.text}"


def ensure_file_exists(path: Path) -> None:
    """Create the file if it doesn't exist."""
    if not path.exists():
        path.touch()


def add_note(path: Path, text: str) -> None:
    """Append a new note to the file."""
    ensure_file_exists(path)
    note = Note(timestamp=datetime.now(), text=text)
    with path.open("a", encoding="utf-8") as f:
        f.write(note.to_markdown() + "\n")
    print("Note added.")


def read_notes(path: Path) -> List[str]:
    """Read all lines from the notes file."""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def list_notes(path: Path, limit: int | None = None) -> None:
    """Print the last N notes (or all if limit is None)."""
    lines = read_notes(path)
    if not lines:
        print("No notes yet.")
        return

    if limit is not None and limit > 0:
        lines = lines[-limit:]

    print("\n".join(lines))


def search_notes(path: Path, keyword: str) -> None:
    """Search notes containing the given keyword (case-insensitive)."""
    lines = read_notes(path)
    if not lines:
        print("No notes yet.")
        return

    keyword_lower = keyword.lower()
    matches = [line for line in lines if keyword_lower in line.lower()]

    if not matches:
        print(f"No notes found containing: {keyword!r}")
        return

    print("\n".join(matches))


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tiny CLI tool for quick timestamped notes."
    )
    parser.add_argument(
        "--file",
        type=str,
        default=str(DEFAULT_FILE),
        help=f"Path to notes file (default: {DEFAULT_FILE})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_parser = subparsers.add_parser("add", help="Add a new note")
    add_parser.add_argument("text", nargs="+", help="Note text")

    # list
    list_parser = subparsers.add_parser("list", help="List last notes")
    list_parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Number of last notes to show (default: all)",
    )

    # search
    search_parser = subparsers.add_parser("search", help="Search notes")
    search_parser.add_argument("keyword", help="Keyword to search for")

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    notes_path = Path(args.file)

    if args.command == "add":
        text = " ".join(args.text)
        add_note(notes_path, text)
    elif args.command == "list":
        list_notes(notes_path, args.limit)
    elif args.command == "search":
        search_notes(notes_path, args.keyword)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
