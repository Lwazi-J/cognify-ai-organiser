"""Request bodies and the shape the model must reply in."""

from datetime import date
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_WORDS = 2000
Category = Literal["work", "study"]
Priority = Literal["high", "medium", "low"]


def clean_title(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This cannot be empty.")
    return value


class ExtractedItem(BaseModel):
    """One action item as the model reports it. An empty string means not stated."""

    title: str
    source_quote: str
    owner: str
    owner_phrase: str
    due_date: str
    due_phrase: str
    category: Category
    group_name: str


class Extraction(BaseModel):
    title: str
    summary: str
    items: list[ExtractedItem]


class NewNote(BaseModel):
    text: str = Field(max_length=20_000)
    written_on: date

    @field_validator("text")
    @classmethod
    def within_limits(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Paste some text first.")
        if len(value.split()) > MAX_WORDS:
            raise ValueError(f"Keep the note under {MAX_WORDS:,} words.")
        return value


class TaskFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(max_length=300)
    owner: str | None = Field(default=None, max_length=100)
    category: Category
    group_name: str | None = Field(default=None, max_length=100)
    due_at: date | None = None
    priority: Priority = "medium"
    estimate_hours: float | None = Field(default=None, gt=0, le=100)

    _title = field_validator("title")(clean_title)


class ConfirmedItem(TaskFields):
    is_mine: bool = True
    due_phrase: str | None = Field(default=None, max_length=200)
    # Sent with the review items so they can be echoed back; it is not stored.
    source_line: str | None = Field(default=None, max_length=300)


class Confirmation(BaseModel):
    items: list[ConfirmedItem] = Field(max_length=100)


class TaskChange(BaseModel):
    """Only the fields that are sent are changed."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, max_length=300)
    category: Category | None = None
    group_name: str | None = Field(default=None, max_length=100)
    due_at: date | None = None
    priority: Priority | None = None
    estimate_hours: float | None = Field(default=None, gt=0, le=100)
    status: Literal["open", "done"] | None = None

    @field_validator("title", "category", "priority", "status")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be empty.")
        return clean_title(value) if isinstance(value, str) else value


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


class TimetableEntry(BaseModel):
    """One timetable line as the model reports it or the user corrects it. Empty means not known."""

    title: str
    date: str
    weekday: str
    start: str
    end: str
    group_name: str


class Timetable(BaseModel):
    entries: list[TimetableEntry]


class ImportConfirmation(BaseModel):
    keep: list[int] = Field(default_factory=list, max_length=500)  # calendar files
    entries: list[TimetableEntry] = Field(default_factory=list, max_length=500)  # timetables
    repeat_until: date | None = None


class GroupRename(BaseModel):
    old: str = Field(min_length=1, max_length=100)
    new: str = Field(max_length=100)

    _new = field_validator("new")(clean_title)


class Question(BaseModel):
    question: str = Field(max_length=500)

    _question = field_validator("question")(clean_title)


class Answer(BaseModel):
    """The shape the model must reply in when asked about notes."""

    found: bool
    answer: str
    note_ids: list[int]
