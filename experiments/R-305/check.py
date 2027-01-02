"""Read nine immutable public blobs in a trusted complete local checkout."""
import hashlib
import os
import statistics
import subprocess
import time

CUT = "7ca2dbbdbac105de9329872108ae8cf1e4424f45"
PINS = [
    ('guides/R-291/index.html', 'edd8b6437ab458cda6d628a68f3794fdae203a33', 5314, '1f204709ab155ec2405c0856656cd76ecd6a06c579d639edf779fe574d7dfda5'),
    ('guides/R-291/README.md', '225850ef03ecc65e419710550245f78cf876001c', 3322, '05888771a6d5b96bbff44d7f1749623db9974f674a6dd249ad425b45ea6f380b'),
    ('guides/R-291/check.cjs', 'b13283b09e0bd3e240711d1c9da88fd1625a2037', 5231, 'aceb7afca84e2df3f3d2e7844b5d0d93eabc3f0fe5bf27a3fa904e468402f80d'),
    ('guides/R-300/index.html', '0f0829779dc0141a7913a5b52a3ef6221955a42e', 4512, 'b6f2a66fe3610fcc6799a9c2c5c7ad281804996bd3330994039df001a1405d4b'),
    ('guides/R-300/README.md', '190fc68319921fae19ea087c97cdbda73c598179', 1691, '5046c8e36f569e0d6ee530882e2543cf1f7f7d2412ee6fb997e9b9b703e03cc8'),
    ('guides/R-300/check.cjs', '73561a7b93594f28082bbdb649c875a3936efd47', 3022, 'eaab52bcc386cdbd6ad2b12f597366229ccba3fc1633126288de5bb84d7961af'),
    ('guides/R-301/index.html', 'fb4ce8e0f0c44c45651f283811c6469fbec41bac', 4961, '398b9808e1293f3373f9d9800e4e28dcdb328ca5ac21378534dbfc6beb7c2c64'),
    ('guides/R-301/README.md', '9c43cf65608b639f59a70f02f336f625a37c547d', 1883, '24ac1fba11037ff40a40d77a8ba176045bbacfa6c32d52de2663427342a37e63'),
    ('guides/R-301/check.cjs', '0189c93b57c25f9cfdb9bc13e8f4f16235b5e5f7', 3404, 'ea568320c80dacb05aee53848306692b48b3b3462e8ffd04a91e5d2656275d56'),
]
SPECS = [CUT + ":" + p for p, *_ in PINS]


def git(*args, data=b""):
    env = dict(os.environ, GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1",
               GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", *args], env=env, input=data, capture_output=True,
                          timeout=5, check=True).stdout


def validate(i, body):
    _, oid, size, digest = PINS[i]
    raw = b"blob %d\0" % size + body
    if (len(body) != size or hashlib.sha256(body).hexdigest() != digest
            or hashlib.sha1(raw).hexdigest() != oid):
        raise ValueError("blob mismatch")
    return body


def separate():
    return [validate(i, git("show", spec)) for i, spec in enumerate(SPECS)]


def read_batch():
    return git("cat-file", "--batch", data=("\n".join(SPECS) + "\n").encode())


def parse(raw):
    pos = 0
    result = []
    for i, (_, oid, size, _) in enumerate(PINS):
        header = f"{oid} blob {size}\n".encode()
        if not raw.startswith(header, pos):
            raise ValueError("missing or unexpected header")
        pos += len(header)
        result.append(validate(i, raw[pos:pos + size]))
        pos += size
        if raw[pos:pos + 1] != b"\n":
            raise ValueError("missing delimiter")
        pos += 1
    if pos != len(raw):
        raise ValueError("extra data")
    return result


def main():
    ref = separate()
    raw = read_batch()
    if parse(raw) != ref:
        raise ValueError("warmup mismatch")
    start = raw.index(b"\n") + 1
    end = start + len(ref[0])
    second = raw.index(b"\n", end + 1) + 2 + len(ref[1])
    bad = [
        raw[end+1:], b"spec missing\n" + raw[end+1:],
        raw[end+1:second] + raw[:end+1] + raw[second:],
        raw[:-2], raw[:-1], raw + b"x", raw.replace(b" blob ", b" tree ", 1),
        b"0"*40 + raw[40:], raw[:45] + b" 0\n" + raw[start:],
        raw[:start] + bytes([raw[start] ^ 1]) + raw[start+1:],
        raw[:end] + b"!" + raw[end+1:]
    ]
    for sample in bad:
        try:
            parse(sample)
        except ValueError:
            continue
        raise ValueError("accepted corrupt input")
    print(len(ref), "exact blobs,", len(bad), "rejected frames")
    times = [[], []]
    for r in range(10):
        for i in (r % 2, 1 - r % 2):
            t = time.perf_counter_ns()
            result = parse(read_batch()) if i else separate()
            if result != ref:
                raise ValueError("different bytes")
            times[i].append((time.perf_counter_ns() - t) / 1e6)
    for label, series in zip(("show x9", "batch x1"), times):
        print(label, "ms min/median/max", *(round(x, 3) for x in
              (min(series), statistics.median(series), max(series))))


if __name__ == "__main__":
    main()
