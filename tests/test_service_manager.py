import subprocess
from unittest.mock import patch

import pytest

from src.service_manager import SCRIPT, configure_service


@pytest.mark.parametrize(
    "error",
    [
        FileNotFoundError(),
        subprocess.TimeoutExpired("bash", 30),
        subprocess.CalledProcessError(3, "bash"),
    ],
)
def test_errors(error):
    with patch("subprocess.run", side_effect=error):
        assert configure_service().status == "FAILED"


@pytest.mark.parametrize(
    "system,answer,allowed",
    [("Windows", "APPLY", False), ("Linux", "no", False), ("Linux", "APPLY", True)],
)
def test_apply(system, answer, allowed):
    with (
        patch("platform.system", return_value=system),
        patch("builtins.input", return_value=answer),
        patch("subprocess.run") as run,
    ):
        result = configure_service(True)
        assert run.called == allowed
        assert (result.status == "SUCCESS") == allowed
        if allowed:
            assert run.call_args.args[0][-1] == "--apply"


def test_default():
    with patch("subprocess.run") as run:
        assert configure_service().status == "SUCCESS"
        assert run.call_args.args[0][1:] == [SCRIPT.as_posix(), "--dry-run"]
        assert run.call_args.kwargs["check"]
