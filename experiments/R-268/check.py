"""Fictional, offline, single reply. Python 3.10+ and OpenSSL 3."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess

TARGET = (
    b"R268 fictional v1\nhttps://github.com/ukaiukai164-a11y/republic-of-peers/issues/5\n"
    b"7427413105\n2027-01-02T08:56:34Z\n"
    b"title c44292c405ddb6a2542f18cb469ec11b19313e49e88a4563fd5834e0be763c6c\n"
    b"body 85887cf9b8f55903f323a2686c846f742d9e14ee97190c17a5c5a9bf61fddbeb\n"
)
REPLY = TARGET + b"1 reply\nFictional example: compare both copies.\n"


def withdrawal(reply):
    return TARGET + b"2 withdraw\n" + sha256(reply).hexdigest().encode() + b"\n"


def ssl(*args, data=b"", check=True):
    return subprocess.run(["openssl", *args], input=data, capture_output=True,
                          timeout=5, check=check)


def sign(folder, raw, key):
    message = folder / "message"
    message.write_bytes(raw)
    sig = ssl("pkeyutl", "-sign", "-rawin", "-inkey", "/dev/stdin", "-in", message,
              data=key).stdout
    (folder / "signature").write_bytes(sig)


def accept(folder, public, history):
    """Caller holds the key, original reply and progress outside the transfer."""
    if history not in ((), (REPLY,)):
        return False
    expected = withdrawal(history[0]) if history else REPLY
    message, sig = folder / "message", folder / "signature"
    if message.read_bytes() != expected or sig.stat().st_size != 64:
        return False
    result = ssl("pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", "/dev/stdin",
                 "-in", message, "-sigfile", sig, data=public, check=False)
    return result.returncode == 0


def demo(root):
    key, other = [ssl("genpkey", "-algorithm", "ED25519").stdout for _ in range(2)]
    public = ssl("pkey", "-pubout", data=key).stdout
    sender = root / "sender"
    sender.mkdir()

    def move(name, raw, signer):
        sign(sender, raw, signer)
        return shutil.copytree(sender, root / name)

    history = ()
    first = move("first", REPLY, key)
    end = withdrawal(REPLY)
    last = move("last", end, key)
    assert not accept(last, public, history)
    assert accept(first, public, history)
    history = (REPLY,)
    cases = [
        (end.replace(b"issues/5", b"issues/6"), key),
        (end.replace(b"body 8", b"body 9"), key),
        (withdrawal(REPLY + b"other"), key),
        (end, other),
    ]
    for i, (raw, signer) in enumerate(cases):
        assert not accept(move(str(i), raw, signer), public, history)
    broken = shutil.copytree(last, root / "broken")
    signature = broken / "signature"
    raw = signature.read_bytes()
    signature.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    assert not accept(broken, public, history)
    assert not accept(first, public, history)
    assert accept(last, public, history)
    history += (end,)
    assert not accept(last, public, history)
    assert not accept(first, public, history)
    assert not accept(first, public, None)
    print("Fictional only: 2 accepted, 10 refused, final state withdrawn")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with TemporaryDirectory() as folder:
        demo(Path(folder))
