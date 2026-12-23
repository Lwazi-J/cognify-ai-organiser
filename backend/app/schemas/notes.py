"""Notes and what the model reads from them."""

from datetime import date

from pydantic import BaseModel, Field, field_validator

from .common import Category
from .tasks import TaskFields

MAX_WORDS = 2000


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


class ConfirmedItem(TaskFields):
    is_mine: bool = True
    due_phrase: str | None = Field(default=None, max_length=200)
    # Sent with the review items so they can be echoed back; it is not stored.
    source_line: str | None = Field(default=None, max_length=300)


class Confirmation(BaseModel):
    items: list[ConfirmedItem] = Field(max_length=100)
