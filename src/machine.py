import re

from pydantic import BaseModel, field_validator

from .logger import logger


class Machine(BaseModel):
    name: str
    os: str
    cpu: str
    ram: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", value):
            raise ValueError("Use 1-63 letters, digits or internal hyphens")
        return value

    @field_validator("os")
    @classmethod
    def validate_os(cls, value):
        systems = {"ubuntu": "Ubuntu", "centos": "CentOS"}
        system = systems.get(value.strip().lower())
        if not system:
            raise ValueError("Choose Ubuntu or CentOS")
        return system

    @field_validator("cpu", "ram")
    @classmethod
    def validate_size(cls, value, info):
        unit, limit = ("vCPU", 128) if info.field_name == "cpu" else ("GB", 1024)
        match = re.fullmatch(rf"([0-9]{{1,4}})\s*(?:{unit})?", value.strip(), re.I)
        if not match or not 1 <= int(match[1]) <= limit:
            raise ValueError(f"Enter a whole number from 1 to {limit} {unit}")
        return f"{int(match[1])}{unit}"

    def to_dict(self):
        return self.model_dump()

    def log_creation(self):
        logger.info("Provisioning %s: %s, %s, %s (simulated)",
                    self.name, self.os, self.cpu, self.ram)
