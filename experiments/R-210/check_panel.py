"""Exercise actual bindings without a display. No pixel or event loop coverage."""
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel


class Widget:
    def __init__(self, parent, **opts):
        self.opts = opts
        self.value = ""
        self.pack = self.grid = self.columnconfigure = Mock()

    def configure(self, **opts):
        self.opts.update(opts)

    def get(self):
        return self.value

    def insert(self, index, value):
        self.value = value

    def delete(self, *args):
        self.value = ""

    def click(self):
        assert self.opts["state"] == "normal"
        self.opts["command"]()


def held(view, message):
    assert message in view.notice.opts["text"]
    assert "verified" not in view.notice.opts["text"]
    assert "Queue open" not in view.status.opts["text"]
    assert "Next   —" in view.status.opts["text"]
    assert not view.step_label.opts["text"]
    for key in ("normal", "low"):
        assert view.buttons[key].opts["state"] == "disabled"


def main():
    with tempfile.TemporaryDirectory() as folder, patch.object(panel, "ttk") as fake:
        fake.Frame = fake.Entry = fake.Label = Widget
        fake.Button.side_effect = Widget
        root = Mock()
        ctl = panel.Controller(folder)
        view = panel.Panel(root, ctl)
        buttons = view.buttons
        assert not list(Path(folder).iterdir())
        buttons["inspect"].click()
        view.inputs[0].value = "-1"
        buttons["join"].click()
        assert not list(Path(folder).iterdir())
        view.inputs[0].value = "7"
        buttons["join"].click()
        assert ctl.state["reserve"] == [7, 12, 2]
        buttons["low"].click()
        assert "Reserve limit" in view.status.opts["text"]
        buttons["pause"].click()
        held(view, "Paused")
        assert buttons["normal"].opts["state"] == "disabled"
        buttons["resume"].click()
        stale = buttons["normal"].opts["command"]
        buttons["normal"].click()
        stale()
        assert "Paper can vanish" in view.evidence.opts["text"]
        assert ctl.state["progress"] == 1
        buttons["normal"].click()
        assert "Complete" in view.status.opts["text"]
        buttons["exit"].click()
        assert "Left" in view.status.opts["text"]
        assert "Complete" in view.status.opts["text"]
        held(view, "No new dispatch")
        assert buttons["normal"].opts["state"] == "disabled"
        close = fake.Button.call_args.kwargs["command"]
        before = ctl.db.read_bytes()
        close()
        root.destroy.assert_called_once()
        assert before == ctl.db.read_bytes()
        with patch.object(panel.Controller, "_read", side_effect=ValueError):
            buttons["inspect"].click()
        assert "Disconnected" in view.status.opts["text"]
        assert view.evidence.opts["text"] == ""
        assert all(b.opts["state"] == "disabled" for k, b in buttons.items() if k != "inspect")
        print("mock controls with real runner OK")

        for interrupted in (False, True):
            with tempfile.TemporaryDirectory() as workspace:
                ctl = panel.Controller(workspace)
                view = panel.Panel(root, ctl)
                buttons = view.buttons
                for key in ("inspect", "join", "normal", "pause"):
                    buttons[key].click()
                held(view, "Paused")
                assert "Unfinished" in view.status.opts["text"]
                if interrupted:
                    buttons["resume"].click()
                    real = subprocess.run

                    def lose_result(argv, **kwargs):
                        return real(argv + (["lost"] if argv[-1] == "tick" else []), **kwargs)

                    with patch("subprocess.run", lose_result):
                        buttons["normal"].click()
                    assert ctl.state is None
                    buttons["inspect"].click()
                    held(view, "Do not retry")
                    assert ctl.allowed() == {"exit"}
                buttons["exit"].click()
                buttons["inspect"].click()
                held(view, "No new dispatch")
                assert "Left" in view.status.opts["text"]
                assert "Paper can vanish" in view.evidence.opts["text"]
                if interrupted:
                    assert "Unknown" in view.status.opts["text"]
                    assert "Do not retry" in view.status.opts["text"]
                    assert "Simulated" not in view.status.opts["text"]
                else:
                    assert "Unfinished" in view.status.opts["text"]
                    assert "Simulated" in view.status.opts["text"]
                assert not ctl.allowed()
        print("held labels and withdrawal after partial progress or lost result OK")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    main()
