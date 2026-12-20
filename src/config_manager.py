import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pydantic import TypeAdapter, ValidationError

from .exceptions import ConfigError, DefinitionError
from .logger import log
from .machine import Machine
from .validator import unique


def check(items: list[Machine]) -> list[Machine]:
    seen = set()
    for item in items:
        try:
            unique(item.name, seen)
        except DefinitionError as exc:
            raise ConfigError(str(exc)) from exc
        seen.add(item.name)
    return items


def load(path: Path) -> list[Machine]:
    log.info("Loading %s", path)
    try:
        raw = json.loads(path.read_text(encoding="utf8"))
        return check(TypeAdapter(list[Machine]).validate_python(raw))
    except ValidationError as exc:
        error = exc.errors(include_input=False)[0]
        raise ConfigError(f"{path} {error['loc']}: {error['msg']}") from exc
    except (OSError, ValueError) as exc:
        raise ConfigError(f"Cannot read {path}: {exc}") from exc


def save(items: list[Machine], path: Path, *, replace: bool = False) -> None:
    data = [item.to_dict() for item in check(items)]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and not replace:
            if load(path) == items:
                return
            raise ConfigError(f"Refusing to overwrite {path}")
        with NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as stream:
            temp = Path(stream.name)
        try:
            temp.write_text(json.dumps(data, indent=4) + "\n", encoding="utf8")
            if replace:
                temp.replace(path)
            else:
                path.hardlink_to(temp)
        finally:
            temp.unlink(missing_ok=True)
        log.info("Saved %s", path)
    except OSError as exc:
        raise ConfigError(f"Cannot save {path}: {exc}") from exc
