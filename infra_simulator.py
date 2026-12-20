import json
import os
import subprocess
from pathlib import Path

from pydantic import ValidationError

from src.logger import logger, setup_logging
from src.machine import Machine

ROOT = Path(__file__).resolve().parent


def get_user_input():
    machines = []
    while True:
        name = input("Enter machine name (or 'done' to finish): ").strip()
        if name.lower() == "done":
            return machines
        if any(machine.name == name.lower() for machine in machines):
            logger.error("Machine name already used.")
            continue
        try:
            machine = Machine(
                name=name,
                os=input("Enter OS (Ubuntu/CentOS): "),
                cpu=input("Enter CPU (e.g., 2vCPU): "),
                ram=input("Enter RAM (e.g., 4GB): "),
            )
            machines.append(machine)
        except ValidationError as exc:
            for error in exc.errors():
                logger.error("%s: %s", error["loc"][0], error["msg"])


def save_instances(machines):
    path = ROOT / "configs/instances.json"
    path.parent.mkdir(exist_ok=True)
    data = [machine.to_dict() for machine in machines]
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if previous != [] and previous != data:
            if input("Replace saved machines? [y/N] ").lower() != "y":
                return False
    temporary = path.with_suffix(".tmp")
    with temporary.open("x", encoding="utf-8") as output:
        json.dump(data, output, indent=4)
        output.write("\n")
    temporary.replace(path)
    logger.info("Saved configs/instances.json")
    return True


def run_setup_script():
    answer = input("Install or start Nginx on THIS LOCAL LINUX HOST? [y/N] ")
    script = ROOT / "scripts/setup_nginx.sh"
    bash = Path(r'C:\Program Files\Git\bin\bash.exe')
    command = [str(bash) if os.name == 'nt' and bash.exists() else 'bash', script.as_posix()]
    if answer.strip().lower() == "y":
        command.append("--confirmed")
    try:
        result = subprocess.run(command, check=True, capture_output=True,
                                text=True, timeout=600)
        logger.info("%s", result.stdout.strip())
        if result.stderr:
            logger.warning("%s", result.stderr.strip())
    except subprocess.CalledProcessError as exc:
        logger.error("Nginx setup failed (%s): %s %s",
                     exc.returncode, exc.stdout, exc.stderr)
        return False
    return True


def main():
    try:
        setup_logging()
        machines = get_user_input()
        if not machines or not save_instances(machines):
            logger.info("No changes made.")
            return 0

        logger.info("Simulated provisioning started.")
        for machine in machines:
            machine.log_creation()
        logger.info("Simulated provisioning completed.")
        return 0 if run_setup_script() else 1
    except (EOFError, KeyboardInterrupt):
        logger.warning("Input cancelled.")
        return 1
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        logger.error("Could not complete setup: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
