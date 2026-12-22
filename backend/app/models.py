"""Request bodies and the shape the model must reply in."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_WORDS = 2000
Category = Literal["work", "study"]
Priority = Literal["high", "medium", "low"]


def clean_title(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Give the task a title.")
    return value


class ExtractedItem(BaseModel):
    """One action item as the model reports it. An empty string means not stated."""

    title: str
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
