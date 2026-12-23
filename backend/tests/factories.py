"""Test data used by more than one kind of test."""


def item(title, owner="", owner_phrase="", due_date="", due_phrase="", source_quote=""):
    return {
        "title": title,
        "source_quote": source_quote,
        "owner": owner,
        "owner_phrase": owner_phrase,
        "due_date": due_date,
        "due_phrase": due_phrase,
        "category": "work",
        "group_name": "",
    }
