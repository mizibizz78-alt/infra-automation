from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import uuid4

from .exceptions import ProvisioningError
from .logger import log
from .machine import Machine


class Status(StrEnum):
    PENDING = "PENDING"
    PROVISIONING = "PROVISIONING"
    RUNNING = "RUNNING"
    FAILED = "FAILED"


@dataclass(frozen=True)
class Result:
    name: str
    status: Status = Status.PENDING
    instance_id: str | None = None
    error: str | None = None


class Provisioner(Protocol):
    def provision(self, machine: Machine) -> Result: ...


class MockProvisioner:
    def provision(self, machine: Machine) -> Result:
        log.info("Simulated %s %s", machine.name, Status.PROVISIONING)
        try:
            identifier = f"sim-{uuid4()}"
        except (ProvisioningError, OSError) as exc:
            log.error("Simulation failed for %s: %s", machine.name, exc)
            return Result(machine.name, Status.FAILED, error=str(exc))
        log.info("Simulated %s RUNNING %s", machine.name, identifier)
        return Result(machine.name, Status.RUNNING, identifier)
