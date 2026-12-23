"""The only module that talks to the language model."""

import logging
import time

from google import genai
from google.genai import types

from ..core.config import Settings

log = logging.getLogger("cognify")

EMBEDDING_MODEL = "gemini-embedding-2"
EMBEDDING_SIZE = 768


class LlmError(Exception):
    """The model could not give an answer. `not_configured` means no API key."""

    def __init__(self, reason: str, not_configured: bool = False):
        super().__init__(reason)
        self.not_configured = not_configured


class GeminiClient:
    def __init__(self, settings: Settings):
        self.api_key = settings.gemini_api_key
        self.model = settings.llm_model

    def _client(self, **options) -> genai.Client:
        if not self.api_key:
            raise LlmError("no API key", not_configured=True)
        # One retry only: a busy model should fail quickly, not keep the user waiting.
        retry = types.HttpRetryOptions(attempts=2)
        return genai.Client(
            api_key=self.api_key, http_options=types.HttpOptions(retry_options=retry, **options)
        )

    def embed(self, text: str) -> list[float]:
        """A list of numbers standing for the meaning of `text`, scaled to length one."""
        try:
            client = self._client(timeout=15_000)  # milliseconds
            reply = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=text,
                config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_SIZE),
            )
            return list(reply.embeddings[0].values)
        except LlmError:
            raise
        except Exception as failure:
            log.warning("model %s failed: %s", EMBEDDING_MODEL, type(failure).__name__)
            raise LlmError(type(failure).__name__) from failure

    def generate_json(self, instructions: str, content: str | list, schema: dict) -> str:
        """Ask for a reply in the shape of `schema` and return the raw JSON text."""
        started = time.perf_counter()
        try:
            # Hold the client in a variable: a temporary one is closed before the request is sent.
            client = self._client()
            reply = client.interactions.create(
                model=self.model,
                system_instruction=instructions,
                input=content,
                response_format={"type": "text", "mime_type": "application/json", "schema": schema},
                store=False,  # do not keep the user's note on the provider's side
                timeout=30,
            )
            text = reply.output_text
        except LlmError:
            raise
        except Exception as failure:  # network, quota, key or model problems
            # The type only: exception text can repeat the note.
            log.warning("model %s failed: %s", self.model, type(failure).__name__)
            raise LlmError(type(failure).__name__) from failure
        log.info("model %s answered in %.0fms", self.model, (time.perf_counter() - started) * 1000)
        return text or ""
