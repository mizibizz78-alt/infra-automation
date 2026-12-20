from .machine import Machine
from .logger import log
from .validator import normalize, unique
from .exceptions import DefinitionError


def collect() -> list[Machine]:
    machines = []
    seen = set()
    while True:
        data = {}
        for field, prompt in zip(
            Machine.model_fields,
            ("Name or done", "OS (Ubuntu/CentOS)", "CPU", "RAM (GB)"),
            strict=True,
        ):
            while True:
                raw = input(prompt + "> ")
                if raw.strip().lower() == "done":
                    return machines
                try:
                    data[field] = normalize(field, raw)
                    if field == "name":
                        unique(data[field], seen)
                    log.debug("Validated %s", field)
                    break
                except DefinitionError as exc:
                    log.warning("%s: %s", field, exc)
        machine = Machine(**data)
        seen.add(machine.name)
        machines.append(machine)
        log.info("Accepted %s", machine)
