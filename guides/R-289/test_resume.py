"""Separate local processes with fictional readings and the real public guide."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'R-220.md'


class Bookmark(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.place('first')
        self.t = int(time.time()) - 30
        self.pin = ''
        self.call('opt-in', 'ready')

    def place(self, name):
        self.cwd = self.root / name
        self.cwd.mkdir(mode=0o700)
        self.state = self.cwd / 'bookmark.json'
        self.guide = self.cwd / SOURCE.name
        shutil.copyfile(SOURCE, self.guide)

    def call(self, action, expect=None, reading=None):
        args = ['20', '2', '2'] if action == 'opt-in' else [self.pin]
        before = self.state.read_bytes() if self.state.exists() else None
        result = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'resume.py'), action, *args],
                                cwd=self.cwd, input=json.dumps(reading), capture_output=True, text=True)
        if expect is None:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertEqual(before, self.state.read_bytes() if self.state.exists() else None)
            return
        self.assertEqual(result.returncode, 0)
        raw = self.state.read_bytes()
        self.pin = hashlib.sha256(raw).hexdigest()
        self.assertEqual(result.stdout.splitlines()[0], self.pin + ' ' + expect)
        self.assertEqual(json.loads(raw)[-1], expect)
        return result.stdout

    def test_resume(self):
        old = self.state.read_bytes()
        self.call('next', 'paused', [self.t, 80, 20])
        self.call('next', None, [self.t+1, 90, 90])
        self.call('renew', None, [self.t, 90, 90])
        one = self.call('renew', 'ready', [self.t+1, 90, 90])
        self.assertIn('1. Design', one)
        saved = self.state.read_bytes()
        self.place('second')
        self.call('next', None, [self.t+2, 80, 80])
        for bad in [old, saved[:-1], saved.replace(b'ready', b'paused')]:
            self.state.write_bytes(bad)
            self.call('next', None, [self.t+2, 80, 80])
        self.state.write_bytes(saved)
        self.call('next', None, [self.t+1, 80, 80])
        two = self.call('next', 'finished', [self.t+2, 80, 80])
        self.assertIn('2. Which', two)
        self.call('next', None, [self.t+3, 80, 80])
        self.call('opt-in')

    def test_stop(self):
        self.guide.write_bytes(b'x' + self.guide.read_bytes()[1:])
        self.call('next', None, [self.t, 90, 90])
        self.call('stop', 'stopped')
        shutil.copyfile(SOURCE, self.guide)
        for action in ['next', 'renew', 'opt-in']:
            self.call(action, None, [self.t, 90, 90])

    def test_unknown(self):
        for data in [None, [self.t, 90], [self.t, True, 90], [self.t, 90, None],
                     [self.t-120, 90, 90], [self.t+300, 90, 90], [self.t, 101, 90]]:
            self.call('next', None, data)
        self.state.write_bytes(b'{}')
        self.pin = hashlib.sha256(b'{}').hexdigest()
        self.call('next', None, [self.t, 90, 90])


if __name__ == '__main__':
    unittest.main()
