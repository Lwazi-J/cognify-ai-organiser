"""The only module that talks to the language model."""

import logging
import time

from google import genai
from google.genai import types

from .config import Settings

log = logging.getLogger("cognify")


class LlmError(Exception):
    """The model could not give an answer. `not_configured` means no API key."""

    def __init__(self, reason: str, not_configured: bool = False):
        super().__init__(reason)
        self.not_configured = not_configured


class GeminiClient:
    def __init__(self, settings: Settings):
        self.api_key = settings.gemini_api_key
        self.model = settings.llm_model

    def generate_json(self, instructions: str, content: str | list, schema: dict) -> str:
        """Ask for a reply in the shape of `schema` and return the raw JSON text."""
        if not self.api_key:
            raise LlmError("no API key", not_configured=True)
        started = time.perf_counter()
        try:
            # Hold the client in a variable: a temporary one is closed before the request is sent.
            client = genai.Client(
                api_key=self.api_key,
                # One retry only: a busy model should fail quickly, not keep the user waiting.
                http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=2)),
            )
            reply = client.interactions.create(
                model=self.model,
                system_instruction=instructions,
                input=content,
                response_format={"type": "text", "mime_type": "application/json", "schema": schema},
                store=False,  # do not keep the user's note on the provider's side
                timeout=30,
            )
            text = reply.output_text
        except Exception as failure:  # network, quota, key or model problems
            # The type only: exception text can repeat the note.
            log.warning("model %s failed: %s", self.model, type(failure).__name__)
            raise LlmError(type(failure).__name__) from failure
        log.info("model %s answered in %.0fms", self.model, (time.perf_counter() - started) * 1000)
        return text or ""
