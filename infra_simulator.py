import argparse
from pathlib import Path
from src.config_manager import load, save
from src.exceptions import ConfigError
from src.input_handler import collect
from src.logger import ROOT, configure, log
from src.provisioner import MockProvisioner, Status
from src.service_manager import configure_service


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Simulate machines and plan local Nginx setup"
    )
    parser.add_argument(
        "--config", type=Path, help="JSON input relative to current directory"
    )
    parser.add_argument("--debug", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--apply",
        action="store_true",
        help="Confirm real Nginx changes on local Linux host",
    )
    mode.add_argument("--dry-run", action="store_true", help="Preview only (default)")
    args = parser.parse_args(argv)
    target = ROOT / "configs/instances.json"
    logfile = ROOT / "logs/provisioning.log"
    try:
        configure(logfile, args.debug)
        log.info("Simulator started")
        machines = load(args.config.resolve()) if args.config else collect()
        if not machines:
            log.warning("No machines requested")
            return 0
        for machine in machines:
            machine.log_creation()
            log.info("%s", machine)
        replace = False
        if target.exists() and load(target) != machines:
            replace = input(f"Replace {target}? Type YES> ") == "YES"
        save(machines, target, replace=replace)
        provider = MockProvisioner()
        results = [provider.provision(machine) for machine in machines]
        success = sum(result.status == Status.RUNNING for result in results)
        failed = len(results) - success
        service = configure_service(args.apply).status if not failed else "SKIPPED"
        log.info(
            "Summary requested=%d simulated_running=%d failed=%d service=%s mode=%s config=%s log=%s",
            len(results),
            success,
            failed,
            service,
            "apply" if args.apply else "dry-run",
            target,
            logfile,
        )
        return int(bool(failed) or service != "SUCCESS")
    except (EOFError, KeyboardInterrupt):
        log.warning("Input interrupted")
        return 130
    except (ConfigError, OSError) as exc:
        log.error("%s", exc, exc_info=args.debug)
        return 1
    except Exception:
        log.critical("Unexpected failure. Use --debug for details", exc_info=args.debug)
        return 1
    finally:
        log.info("Simulator stopped")


if __name__ == "__main__":
    raise SystemExit(main())
