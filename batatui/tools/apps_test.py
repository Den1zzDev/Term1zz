"""Exercise the application gallery, terminal modes and network client offline."""
import json
import os
import pty
import subprocess
import tempfile
import termios
import time
from pathlib import Path

from app_reference import CALLS
from compare import frame
from terminal_test import BIN, resize, until


def exercise(directory, args, steps, exit_key=b'q', result=None, status=0, wait_for_child=False):
    master, slave = pty.openpty()
    resize(slave, 100, 30)
    saved = termios.tcgetattr(slave)
    pending = bytearray()
    env = dict(os.environ, PATH=f"{directory}:{os.environ['PATH']}")
    proc = subprocess.Popen([BIN, *args], cwd=directory, env=env,
                            stdin=slave, stdout=slave, stderr=slave)
    try:
        inline = args == ['app', 'inline']
        until(master, pending, b"\x1b[s" if inline else b"\x1b[?1049h")
        for key, expected in steps:
            if key == 'resize':
                resize(slave, 120, 40)
            elif key:
                os.write(master, key)
            until(master, pending, expected)
        if wait_for_child:
            deadline = time.monotonic() + 2
            while not (directory / 'pid').exists() and time.monotonic() < deadline:
                time.sleep(.01)
            assert (directory / 'pid').exists()
        os.write(master, exit_key)
        until(master, pending, b"\x1b[?25h" if inline else b"\x1b[?1049l")
        if result:
            until(master, pending, result)
        assert proc.wait(timeout=3) == status
        assert termios.tcgetattr(slave) == saved, f"raw mode leaked in {args}"
    except Exception as err:
        raise AssertionError(args) from err
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)


def test_apps(directory):
    mock = directory / "curl"
    data = [{"number": i, "title": f"Test PR {i}", "html_url": f"https://example.org/{i}"}
            for i in range(1, 32)]
    mock.write_text("#!/bin/sh\nsleep .05\ncat <<'EOF'\n" + json.dumps(data) + "\nEOF\n")
    mock.chmod(0o755)
    cases = {
        'async-github': [(None, b'Loading'), (None, b'Test PR 1'), (b'j'*28, b'Test PR 29')],
        'popup': [(None, b'Content'), (b'p', b'Lorem ipsum')],
        'demo': [(None, b'Batatui Demo'), (b'l', b'Servers')],
        'demo2': [(None, b'Batatui'), (b'l', b'Blood Pudding'), (b'l', b'Inbox'),
                  (b'l', b'castle.dracula'), (b'l', b'Transylvania'), (b'j'*34, b'bats!')],
        'hyperlink': [(None, b'\x1b]8;;https://example.com\x07E\x1b]8;;\x07')],
        'inline': [(None, b'Progress'), (None, b'download')],
        'input-form': [(None, b'First Name'), (b'Ada\tLovelace\t36', b'36')],
        'user-input': [(None, b'Messages'), (b'e', b'Esc'),
                       (b'\x1b[200~coffee\x1b[201~\r', b'0: coffee'), (b'\x1b', b'start editing')],
        'mouse-drawing': [(None, b'\x1b[?1003h'), (b'\x1b[<0;4;4M\x1b[<32;9;4M', '█'.encode())],
        'todo-list': [(None, b'TODO Info'), (b'j', b'inner voice')],
        'tracing': [(None, b'Tracing example'), (b'w', b"Char('w')"), ('resize', b'Resize')],
        'volatility-surface': [(None, b'plasma'), (b' p', b'Paused')],
    }
    names = subprocess.check_output([BIN, '--plain'], text=True).split('Apps: ')[1].split()
    assert sorted(CALLS) == names
    for name in names:
        for w,h in [(1,1), (20,7), (80,24), (120,40)]:
            frame([BIN, '--cells', 'app'], name, w, h, 0, 0)
        steps = cases.get(name, [(None, b'\x1b[2J')])
        if name == 'input-form':
            exercise(directory, ['app', name], steps, b'\r', b'"value": 36')
        else:
            exercise(directory, ['app', name], steps)
    assert "Char('w')" in (directory / 'tracing.log').read_text()
    exercise(directory, [], [(None, b'Batatui'), (b'\t', b'advanced-widget-impl'),
                             (b'j\r', b'Test PR 1'), (b'q', b'Batatui')])
    exercise(directory, ['app','panic'], [(b'h', b'Disabled')], b'p', b'intentional demo panic', 1)
    mock.write_text('#!/bin/sh\necho "bad data"\n')
    exercise(directory, ['app','async-github'], [(None, b'Could not load')])
    mock.write_text('#!/bin/sh\necho $$ > pid\nexec sleep 30\n')
    exercise(directory, ['app','async-github'], [(None, b'Loading')], wait_for_child=True)
    pid = int((directory/'pid').read_text())
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        pass
    else:
        raise AssertionError("fetch process was left running")
    print(f"{len(names)} apps passed at four sizes and in a PTY, plus four interaction scenarios")


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test_apps(Path(tmp))
