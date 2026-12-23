"""Types shared by the request bodies."""

from typing import Literal

Category = Literal["work", "study"]
Priority = Literal["high", "medium", "low"]


def clean_title(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This cannot be empty.")
    return value
