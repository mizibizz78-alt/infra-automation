from pathlib import Path

import pytest

from src.config_manager import ConfigError, load, save
from src.machine import Machine


def test_roundtrip(tmp_path):
    path = tmp_path / "sub/data"
    items = [Machine(name="a", os="ubuntu", cpu=2, ram=4)]
    save(items, path)
    save(items, path)
    with pytest.raises(ConfigError):
        save([], path)
    assert load(path) == items
    save([], path, replace=True)
    assert load(path) == []


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "{",
        "[{}]",
        '[{"name":"A","os":"ubuntu","cpu":1,"ram":2},{"name":"a","os":"ubuntu","cpu":1,"ram":2}]',
    ],
)
def test_bad(tmp_path, raw):
    path = tmp_path / "data"
    if raw:
        path.write_text(raw)
    with pytest.raises(ConfigError):
        load(path)


def test_permission(tmp_path, monkeypatch):
    def denied(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "write_text", denied)
    with pytest.raises(ConfigError, match="denied"):
        save([], tmp_path / "data")
    assert not list(tmp_path.iterdir())
