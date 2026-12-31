"""Disposable synthetic portability test. Run with python3 -I."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import Mock


def export(source, write, *, consent=False):
    if consent is not True:
        return
    notes = json.loads(source.read_bytes())
    write("".join(n["body"] + "\n" for n in notes
                  if n.get("visibility") == "public").encode("utf-8"))


def trial():
    notes = [
        dict(body="公開案", visibility="public"),
        dict(body="hidden-A", visibility="private"),
        dict(body="異議あり", visibility="public"),
        dict(body="unknown-B"),
        dict(body="hidden-C", visibility="private"),
        dict(body="再検討", visibility="public"),
    ]
    markers = [f"meta-{i}" for i in range(6)]
    for note, marker in zip(notes, markers):
        note["metadata"] = marker
    excluded = markers + ["hidden-A", "unknown-B", "hidden-C"]
    expected = "公開案\n異議あり\n再検討\n".encode()
    with TemporaryDirectory() as dest:
        output = Path(dest, "notes.txt")
        with TemporaryDirectory() as scratch:
            source = Path(scratch, "mixed.json")
            source.write_bytes(json.dumps(notes, ensure_ascii=False).encode())
            copy = Path(scratch, "full.json")
            shutil.copyfile(source, copy)
            full = copy.read_bytes()
            assert full == source.read_bytes()
            assert all(x.encode() in full for x in excluded)
            writer = Mock(wraps=output.write_bytes)
            export(source, writer)
            export(source, writer, consent=False)
            writer.assert_not_called()
            assert not list(Path(dest).iterdir())
            export(source, writer, consent=True)
            writer.assert_called_once_with(expected)
            data = output.read_bytes()
            assert data == expected and not any(x.encode() in data for x in excluded)
            print("full", len(full), "refusal writes 0, export", len(data))

        assert not source.exists() and not copy.exists()
        reader = """
import sys
from pathlib import Path

def deny_socket(event, args):
    if event.startswith('socket.'):
        raise RuntimeError('offline reader')

sys.addaudithook(deny_socket)
p = Path('notes.txt')
text = p.read_text(encoding='utf-8')
p.write_text(text + '追記' + chr(10), encoding='utf-8')
"""
        subprocess.run([sys.executable, "-I", "-S", "-c", reader],
                       cwd=dest, env={}, check=True)
        assert output.read_bytes() == expected + "追記\n".encode()
        print("edited", output.stat().st_size)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    trial()
