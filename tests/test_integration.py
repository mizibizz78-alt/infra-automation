import pytest

import infra_simulator as app
from src.config_manager import load
from src.logger import ROOT, log


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)
    yield
    for handler in log.handlers[:]:
        handler.close()
        log.removeHandler(handler)


def test_example(tmp_path):
    assert app.main(["--config", str(ROOT / "configs/instances.example.json")]) == 0
    output = (tmp_path / "logs/provisioning.log").read_text(encoding="utf8")
    assert "requested=2 simulated_running=2 failed=0 service=SUCCESS" in output
    assert output.count("Would validate") == 1


def test_interactive(tmp_path, monkeypatch):
    answers = iter(
        ["-", "X", "bad", "ubuntu", "0", "2", "4", "x", "y", "centos", "1", "1", "done"]
    )
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    assert app.main(["--debug", "--dry-run"]) == 0
    assert [m.name for m in load(tmp_path / "configs/instances.json")] == ["x", "y"]


@pytest.mark.parametrize("error", [EOFError, KeyboardInterrupt])
def test_interrupt(monkeypatch, error):
    def stop(_):
        raise error

    monkeypatch.setattr("builtins.input", stop)
    assert app.main([]) == 130


def test_missing(tmp_path):
    assert app.main(["--config", str(tmp_path / "missing")]) == 1
