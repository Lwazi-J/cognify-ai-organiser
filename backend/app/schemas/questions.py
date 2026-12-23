"""Questions about saved notes."""

from pydantic import BaseModel, Field, field_validator

from .common import clean_title


class Question(BaseModel):
    question: str = Field(max_length=500)

    _question = field_validator("question")(clean_title)


class Answer(BaseModel):
    """The shape the model must reply in when asked about notes."""

    found: bool
    answer: str
    note_ids: list[int]
