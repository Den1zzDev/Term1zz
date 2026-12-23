"""PTY smoke test. Run with the compiled Blood executable in the project root."""
import fcntl
import os
import pty
import select
import struct
import subprocess
import termios
import time
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / "batatui"

def resize(fd, w, h):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", h, w, 0, 0))

def until(fd, pending, expected, timeout=4):
    result = pending
    deadline = time.monotonic() + timeout
    while expected not in result and time.monotonic() < deadline:
        if select.select([fd], [], [], 0.1)[0]:
            result += os.read(fd, 65536)
    assert expected in result, (expected, result[-180:])
    del pending[:pending.index(expected)+len(expected)]

def exercise(name, steps):
    master, slave = pty.openpty()
    resize(slave, 80, 24)
    saved = termios.tcgetattr(slave)
    pending = bytearray()
    proc = subprocess.Popen([BIN]+([name] if name else []), stdin=slave, stdout=slave, stderr=slave)
    try:
        until(master,pending, b"\x1b[s" if name == "logo" else b"\x1b[?1049h")
        for key, expected in steps:
            if key == "resize":
                resize(slave, 91, 28)
            elif key:
                os.write(master,key)
            until(master,pending,expected)
        os.write(master,b"q")
        if name != "logo":
            until(master,pending,b"\x1b[?1049l")
        assert proc.wait(timeout=3) == 0
        assert termios.tcgetattr(slave) == saved, f"raw mode leaked in {name}"
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)

if __name__ == "__main__":
    exercise("", [(None,b"Batatui"),(b"jj\r",b"Block Widget"),(b"\x1b",b"Batatui")])
    exercise("table", [(None,b"Eggplant"),(b"\x1b[B",b"Tomato"),("resize",b"\x1b[28;1H"),(b"Gl",b"Garlic")])
    exercise("tabs", [(None,b"Tab1"),(b"ll",b"Render")])
    exercise("list", [(None,b"Item 1"),(b"j",b"Item 2")])
    exercise("scrollbar", [(None,b"Horizontal"),(b"l",b"1")])
    exercise("collapsed-borders", [(None,b"Top Block"),(b"\x1b[B",b"Bottom Block")])
    exercise("logo", [(None,b"Powered by")])
    exercise("line-gauge", [(None,b"LineGauge Example"),(b"r",b"\x1b[0m")])
    exercise("sparkline", [(None,b"Sparkline Widget"),(None,b"\x1b[?25l")])
    print("9 PTY scenarios passed")
