import os
import platform
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .exceptions import ServiceError
from .logger import ROOT, log

SCRIPT = ROOT / "scripts/setup_nginx.sh"


@dataclass(frozen=True)
class Execution:
    status: str
    code: int | None = None


def find_bash() -> str:
    if os.name == "nt":
        git = (
            Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            / "Git/bin/bash.exe"
        )
        if git.is_file():
            return str(git)
    bash = shutil.which("bash")
    if not bash:
        raise FileNotFoundError("Install Git Bash or run Python inside WSL/Linux")
    return bash


def configure_service(apply: bool = False) -> Execution:
    mode = "--apply" if apply else "--dry-run"
    log.info("Local Nginx %s", mode)
    env = os.environ.copy()
    env.pop("BASH_ENV", None)
    env.pop("INFRA_LOCAL_CONFIRMED", None)
    try:
        bash = find_bash()
        if apply:
            if platform.system() != "Linux":
                raise ServiceError("Run inside WSL or Linux for local installation")
            if (
                input(
                    "Install/start Nginx on THIS LOCAL LINUX HOST? Type APPLY to confirm> "
                )
                != "APPLY"
            ):
                raise ServiceError("Local installation cancelled")
            env["INFRA_LOCAL_CONFIRMED"] = "yes"
        result = subprocess.run(
            [bash, SCRIPT.as_posix(), mode],
            capture_output=True,
            encoding="utf8",
            errors="replace",
            timeout=600 if apply else 30,
            check=True,
            env=env,
        )
    except subprocess.CalledProcessError as exc:
        log.error("Bash exit %s: %s %s", exc.returncode, exc.stdout, exc.stderr)
        return Execution("FAILED", exc.returncode)
    except (OSError, ServiceError, subprocess.TimeoutExpired) as exc:
        log.error("Service failed: %s", exc)
        return Execution("FAILED")
    log.info("%s", result.stdout.strip())
    if result.stderr:
        log.warning("%s", result.stderr.strip())
    return Execution("SUCCESS", result.returncode)
