"""Tasks."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .common import Category, Priority, clean_title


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


class GroupRename(BaseModel):
    old: str = Field(min_length=1, max_length=100)
    new: str = Field(max_length=100)

    _new = field_validator("new")(clean_title)
