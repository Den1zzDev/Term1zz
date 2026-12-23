"""Reproduce the widget, app, layout, terminal and external package checks."""
from pathlib import Path
import random
import subprocess
import sys

from app_reference import APPS, CALLS, build_driver
from compare_apps import compare as compare_apps
from compare import frame
from reference import ORACLE, ROOT, EXAMPLES, build


def run(*command):
    subprocess.run(command, cwd=ROOT, check=True)


def python(script, *args):
    run(sys.executable, ROOT / "tools" / script, *args)


def sweep():
    count = 0
    for name in ["scrollbar", "line-gauge", "sparkline"]:
        for w, h in [(40, 12), (80, 24), (121, 39)]:
            for i in range(w + 1 if name == "line-gauge" else 100):
                args = name, w, h, i, 99 - i if name == "scrollbar" else 0
                expected = frame([ORACLE], *args)
                actual = frame([ROOT / "batatui", "--cells"], *args)
                if expected != actual:
                    at = next(j for j, cell in enumerate(expected) if cell != actual[j])
                    raise ValueError(f"{args} cell ({at % w}, {at // w}) "
                                     f"{expected[at]!r} != {actual[at]!r}")
                count += 1
    print(f"{count} frames matched across the animation and scroll sweeps")
    return count


def verify_apps():
    assert set(CALLS) == {p.name for p in APPS.iterdir() if (p / "src/main.rs").exists()}
    build_driver()
    sizes = ["80x24", "120x40"]
    cases = [(CALLS, sizes, 0), (["demo2"], ["81x18"], 0),
             (["release-header"], ["68x16"], 0), (["inline"], ["80x8"], 0),
             (["popup", "panic", "todo-list", "custom-widget"], sizes, 1),
             (["table", "chart", "gauge", "canvas"], sizes, 10)]
    for name, states in [("demo", 3), ("demo2", 5), ("constraints", 6), ("flex", 7)]:
        for i in range(1, states):
            cases.append(([name], sizes + (["81x18"] if name == "demo2" else []), i))
    total = 0
    for names, dimensions, state in cases:
        if compare_apps(names, dimensions, state, quiet=True):
            raise ValueError(f"Application mismatch at state {state}")
        total += len(names)*len(dimensions)
    # Exercise both mascot eye colors, every ingredient, message and route,
    # and every weather progress step through the completion label.
    for tab, rows in enumerate([2, 11, 5, 29, 35]):
        dimensions = sizes + ["81x18"]
        for row in range(1, rows):
            if compare_apps(["demo2"], dimensions, tab, quiet=True, column=row):
                raise ValueError(f"demo2 mismatch on tab {tab} at row {row}")
            total += len(dimensions)
    print(f"All {total} app frames passed layout and Batatui theme checks")


def verify():
    if len(sys.argv) > 1 or not ORACLE.exists() or not EXAMPLES.exists():
        build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.home() / "ratatui")
    run("blood", "check")
    run("blood", "test", "--engine", "native")
    run("blood", "build")
    run("sh", "tools/consumer_test.sh")
    python("terminal_test.py")
    python("apps_test.py")
    verify_apps()
    python("layout_cases.py")
    sizes = [
        "1x1", "10x5", "12x12", "16x10", "20x7", "22x12", "25x8", "29x9",
        "32x8", "40x12", "47x19", "51x18", "64x20", "71x21", "79x23", "80x24",
        "81x25", "98x28", "100x30", "120x40", "121x39", "132x42", "160x50",
    ]
    rng = random.Random(42)
    sizes.extend(f"{rng.randint(5,180)}x{rng.randint(5,60)}" for _ in range(50))
    python("compare.py", *(arg for size in sizes for arg in ("--size", size)))
    dynamic = ["list", "table", "tabs", "scrollbar", "collapsed-borders", "line-gauge", "logo", "sparkline"]
    states = ["1,2", "2,1", "3,2", "4,1", "9,2", "23,2"]
    for state in states:
        python("compare.py", *dynamic, "--state", state, "--size", "80x24",
               "--size", "42x8", "--size", "57x15")
    count = len(sizes)*17 + len(dynamic)*len(states)*3 + sweep()
    print(f"All {count} widget frames matched Ratatui v0.30.2 with Batatui logo artwork")


if __name__ == "__main__":
    verify()
