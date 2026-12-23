"""What is kept from the model's reading of a note."""

from app.schemas.notes import Extraction
from app.services.notes import check_items
from tests.factories import item


def test_speaker_label_names_the_owner():
    note = "[00:01] Priya: the contract expires, I'll review it.\nMe: I can do the onboarding doc."
    reply = Extraction.model_validate(
        {
            "title": "t",
            "summary": "s",
            "items": [
                item("Review the contract", "Priya", "I'll review it"),
                item("Claimed as mine", "Me", "I'll review it"),
                item("Ambiguous", "Priya", "I"),
                item("Onboarding doc", "Me", "I can do"),
            ],
        }
    )
    owners = [(i["owner"], i["is_mine"]) for i in check_items(reply, note, "Demo User")]
    assert owners == [("Priya", False), (None, True), (None, True), ("Me", True)]


def test_each_item_shows_the_line_it_came_from():
    long = "We met about the launch and agreed on many things. " * 3
    note = f"Priya: I saw the draft. I'll review it.\n{long}Ben will book the room. Then lunch."
    quotes = ["i'll  review it", "Ben will book the room", "Sipho will pay", ""]
    reply = {
        "title": "t",
        "summary": "s",
        "items": [item(f"Do {i}", source_quote=q) for i, q in enumerate(quotes)],
    }
    lines = [i["source_line"] for i in check_items(Extraction.model_validate(reply), note, "Alice")]
    assert lines == ["Priya: I saw the draft. I'll review it.", "Ben will book the room.", None, None]
