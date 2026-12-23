"""The weekly profile."""

from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

CLOCK = r"^([01]\d|2[0-3]):[0-5]\d$"


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["student", "employee", "both"]
    work_days: list[int] = Field(default_factory=list, max_length=7)  # Monday is 0
    work_start: str | None = Field(default=None, pattern=CLOCK)
    work_end: str | None = Field(default=None, pattern=CLOCK)
    sleep_hours: float = Field(default=8, ge=4, le=12)
    ready_hours: float = Field(default=1, ge=0, le=4)
    travel_hours: float = Field(default=1, ge=0, le=4)
    timezone: str = Field(default="UTC", max_length=64)

    @field_validator("timezone")
    @classmethod
    def known_zone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except Exception as failure:
            raise ValueError("That time zone is not known.") from failure
        return value

    @model_validator(mode="after")
    def working_hours(self):
        if self.kind == "student":
            self.work_days, self.work_start, self.work_end = [], None, None
            return self
        if not self.work_days or any(day not in range(7) for day in self.work_days):
            raise ValueError("Choose your working days.")
        if not self.work_start or not self.work_end:
            raise ValueError("Give the time work starts and ends.")
        if self.work_start == self.work_end:
            raise ValueError("Work cannot start and end at the same time.")
        self.work_days = sorted(set(self.work_days))
        return self
