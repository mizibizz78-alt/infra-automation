from pydantic import BaseModel, ConfigDict, ValidationInfo, field_validator

from .logger import log
from .validator import normalize


class Machine(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)
    name: str
    os: str
    cpu: str
    ram: str

    @field_validator("*", mode="before")
    @classmethod
    def validate_field(cls, value: object, info: ValidationInfo) -> str:
        return normalize(info.field_name, value)

    def to_dict(self) -> dict[str, str]:
        return self.model_dump()

    def __str__(self) -> str:
        return f"{self.name} ({self.os}, {self.cpu}, {self.ram})"

    def log_creation(self) -> None:
        log.info("Validated machine definition created for %s", self.name)
