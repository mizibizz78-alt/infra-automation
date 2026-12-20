import pytest
from pydantic import ValidationError

from src.machine import Machine


@pytest.mark.parametrize(
    "field,value",
    [
        (k, v)
        for k, values in {
            "name": ["", "-a", "a-", "a_b", "a" * 64, 5],
            "os": ["Windows"],
            "cpu": [0, 129, -1, True, "2GB"],
            "ram": [0, 1025, 2.5, "x"],
        }.items()
        for v in values
    ],
)
def test_invalid(field, value):
    with pytest.raises(ValidationError):
        Machine(**({"name": "a", "os": "ubuntu", "cpu": 1, "ram": 1} | {field: value}))


def test_limits():
    assert Machine(name="a" * 63, os="centOS", cpu=128, ram=1024).ram == "1024GB"
