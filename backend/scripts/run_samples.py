"""Run the sample notes through the real model and record what came back.

Usage, from backend/: python -m scripts.run_samples
Needs GEMINI_API_KEY in backend/.env. Writes samples/notes/results.md.
"""

import sys
import time
from datetime import date

from app.core.config import BACKEND_DIR, load_settings
from app.llm.client import GeminiClient, LlmError
from app.services import notes

SAMPLES = BACKEND_DIR.parent / "samples" / "notes"
WRITTEN_ON = {
    "1-team-standup.txt": date(2026, 12, 14),
    "2-study-group.txt": date(2026, 12, 15),
    "3-meeting-transcript.txt": date(2026, 12, 16),
}


def main() -> None:
    settings = load_settings()
    model = GeminiClient(settings)
    lines = [
        "# Results on the sample notes",
        "",
        f"Model `{settings.llm_model}`, run on {date.today().isoformat()} "
        "with `backend/scripts/run_samples.py`.",
        "Owners and dates are shown after the server's checks. A dash means none was kept.",
    ]
    for name, written in WRITTEN_ON.items():
        text = (SAMPLES / name).read_text(encoding="utf-8")
        content = f"Date written: {written.isoformat()} ({written:%A})\nNote:\n{text}"
        started = time.time()
        try:
            result = notes.ask(model, content)
        except LlmError as failure:
            sys.exit(f"{name}: the model failed ({failure}). results.md was not changed.")
        lines += [
            "",
            f"## {name} (written {written:%A %d %B %Y})",
            "",
            result.summary,
            "",
            "| Action | Owner | Due | Words it came from | Type |",
            "|---|---|---|---|---|",
        ]
        for item in notes.check_items(result, text, "Demo User"):
            phrase = f"“{item['due_phrase']}”" if item["due_phrase"] else "-"
            lines.append(
                f"| {item['title']} | {item['owner'] or '-'} | {item['due_at'] or '-'} "
                f"| {phrase} | {item['category']} |"
            )
        print(f"{name}: {time.time() - started:.1f}s")
    (SAMPLES / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
