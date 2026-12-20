import re

from .exceptions import DefinitionError


def normalize(field: str, value: object) -> str:
    text = str(value).strip()
    if field == "name":
        if not isinstance(value, str) or not re.fullmatch(
            r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", text
        ):
            raise DefinitionError("Use 1-63 letters, digits or internal hyphens")
        return text.lower()
    if field == "os":
        system = {"ubuntu": "Ubuntu", "centos": "CentOS"}.get(text.lower())
        if not system:
            raise DefinitionError("Choose Ubuntu or CentOS")
        return system
    unit, limit = {"cpu": ("vCPU", 128), "ram": ("GB", 1024)}[field]
    match = re.fullmatch(rf"([0-9]{{1,10}})\s*(?:{unit})?", text, re.IGNORECASE)
    if not match or not 1 <= int(match[1]) <= limit:
        raise DefinitionError(f"Expected 1-{limit} {unit} as a whole number")
    return f"{int(match[1])}{unit}"


def unique(name: str, seen: set[str]) -> None:
    if name in seen:
        raise DefinitionError(f"Duplicate machine name {name}")
