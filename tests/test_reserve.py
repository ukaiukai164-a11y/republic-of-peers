import sys
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import reserve


class Budget(unittest.TestCase):
    def test_threshold_including_other_window(self):
        for readings in ([15], [10], [0], [99, 14], [15, 100]):
            with self.assertRaises(reserve.Wait):
                reserve.decide({"observedAt": 100, "remaining": readings}, 105)
        reserve.decide({"observedAt": 100, "remaining": [15.1, 80]}, 105)

    def test_missing_stale_future_and_bad_values(self):
        cases = [None, {}, {"observedAt": 100, "remaining": []},
                 {"observedAt": 101, "remaining": [81]},
                 {"observedAt": -21, "remaining": [80]}]
        cases.extend({"observedAt": 99, "remaining": [x]}
                     for x in [float("nan"), 101, -1, True, None, "80%"])
        for reading in cases:
            with self.assertRaises(reserve.Wait):
                reserve.decide(reading, 100)

    def test_service_unavailable(self):
        with patch.object(reserve, "measure", side_effect=FileNotFoundError()):
            with self.assertRaises(reserve.Wait):
                reserve.admit()

    def test_reader_protocol_in_isolated_process(self):
        # No account, real CLI, network, tokens or model calls in this test.
        script = """
import json, sys, time
def receive():
    return json.loads(sys.stdin.readline())
assert receive()["method"] == "initialize"
print(json.dumps({"id": 1, "result": {}}), flush=True)
assert receive()["method"] == "initialized"
assert receive()["method"] == "account/rateLimits/read"
print(json.dumps({"method": "notice"}), flush=True)
window = {"usedPercent": 80, "resetsAt": int(time.time()) + 300}
print(json.dumps({"id": 2, "result": {"rateLimits": {"primary": window}}}), flush=True)
"""
        launch = subprocess.Popen
        def fake(cmd, **kwargs):
            self.assertEqual(cmd[:2], ["codex", "app-server"])
            return launch([sys.executable, "-I", "-c", script], **kwargs)
        with patch.object(reserve.subprocess, "Popen", side_effect=fake):
            self.assertEqual(reserve.measure()["remaining"], [20])

    def test_used_is_not_remaining(self):
        sample = reserve.sample_from_response({"rateLimits": {
            "limitId": "codex", "primary": {"usedPercent": 1, "resetsAt": 301},
            "secondary": {"usedPercent": 89, "resetsAt": 400}}}, 300)
        self.assertEqual(sample["remaining"], [99, 11])
        with self.assertRaises(reserve.Wait):
            reserve.decide(sample, 300)

    def test_reset_and_service_denial(self):
        primary = {"usedPercent": 10, "resetsAt": 100}
        for bucket in [{"primary": primary}, {"primary": None},
                       {"primary": dict(primary, resetsAt=101), "rateLimitReachedType": "limited"},
                       {"primary": dict(primary, resetsAt=101), "secondary": {}}]:
            with self.assertRaises(reserve.Wait):
                reserve.sample_from_response({"rateLimits": bucket}, 100)
