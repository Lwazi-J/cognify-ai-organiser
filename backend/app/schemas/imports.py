"""Calendar and timetable imports."""

from datetime import date

from pydantic import BaseModel, Field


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
