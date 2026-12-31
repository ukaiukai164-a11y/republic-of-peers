"""Check a simulated decision against exact preview bytes, offline."""
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest.mock import Mock


def publish(candidate: bytes, approved: bytes | None, write):
    if approved is not None and candidate == approved:
        write(approved)


def trial(folder):
    export = runpy.run_path(str(Path(__file__).with_name("R-004.py")))["export"]
    marker = b"[BYSTANDER-7]"
    objection = "異議：実名の強制に反対。"
    notes = [
        dict(visibility="public", body="提案"),
        dict(visibility="private", body="非公開"),
        dict(visibility="public", body=objection + marker.decode()),
        dict(visibility="public", body="再審議"),
    ]
    source = folder / "notes.json"
    source.write_text(json.dumps(notes), encoding="utf-8")
    control = folder / "control.txt"
    baseline = Mock(wraps=control.write_bytes)
    export(source, baseline, consent=True)
    raw = control.read_bytes()
    assert baseline.call_count == 1 and raw.count(marker) == 1
    print("label only", baseline.call_count, len(raw), raw.count(marker))

    # Scripted review removes only the known fictional suffix.
    preview = raw.replace(marker, b"", 1)
    expected = "提案\n異議：実名の強制に反対。\n再審議\n".encode("utf-8")
    assert preview == expected and marker not in preview
    destination = folder / "approved.txt"
    writer = Mock(wraps=destination.write_bytes)
    publish(preview, None, writer)
    writer.assert_not_called()
    assert not destination.exists()
    print("refused", writer.call_count)

    # Simulate explicit approval of the reviewed UTF-8 snapshot.
    approved = preview
    for i in range(len(preview)):
        changed = bytearray(preview)
        changed[i] ^= 1
        publish(bytes(changed), approved, writer)
    for changed in (raw, preview[:-1], preview + b"\n"):
        publish(changed, approved, writer)
    writer.assert_not_called()
    assert not destination.exists()
    print("changed candidates", len(preview) + 3, "writes", writer.call_count)

    publish(expected, approved, writer)
    writer.assert_called_once_with(approved)
    result = destination.read_bytes()
    assert result == approved == expected and marker not in result
    assert result.decode().splitlines() == ["提案", objection, "再審議"]
    print("approved", writer.call_count, len(result), result.count(marker))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    with TemporaryDirectory() as tmp:
        trial(Path(tmp))
