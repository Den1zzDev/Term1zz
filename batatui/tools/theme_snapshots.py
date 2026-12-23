"""Full cell fingerprints for Batatui's artwork and application palette."""
from hashlib import sha256
from pathlib import Path
import json

from app_reference import CALLS
from compare import frame
from reference import ROOT

FILE = Path(__file__).with_name("theme_snapshots.json")


def fingerprint(cells):
    return sha256("\n".join(cells).encode()).hexdigest()


def key(name, size, state, column):
    return f"{name} {size} {state} {column}"


def cases():
    # The calendar explorer uses today's date. Demo2 always shows Halloween.
    for name in sorted(CALLS.keys() - {"calendar-explorer"}):
        yield name, "80x24", 0, 0
    for size in ["81x18", "80x24", "120x40"]:
        for eye in [0, 1]:
            yield "demo2", size, 0, eye
    for size in ["68x16", "120x40"]:
        yield "release-header", size, 0, 0
    for tab in range(1, 5):
        yield "demo2", "81x18", tab, 0
    for tab, row in [(1, 10), (2, 4), (3, 28), (4, 34)]:
        yield "demo2", "81x18", tab, row


if __name__ == "__main__":
    snapshots = {}
    for name, size, state, column in cases():
        w, h = map(int, size.split("x"))
        cells = frame([ROOT / "batatui", "--cells", "app"], name, w, h, state, column)
        snapshots[key(name, size, state, column)] = fingerprint(cells)
    FILE.write_text(json.dumps(snapshots, indent=2, sort_keys=True) + "\n")
