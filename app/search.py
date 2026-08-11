import json
import logging
import re

from google import genai

logger = logging.getLogger(__name__)

# Current (as of Aug 2026) free-tier Flash-family model — verified against
# ai.google.dev's model list, pricing page, and SDK quickstart rather than
# assumed from memory, since free-tier model availability shifts often and
# Pro models are no longer free.
GEMINI_MODEL = "gemini-3.6-flash"

_SEARCH_INSTRUCTIONS = (
    "You are matching a natural-language query against a hardware inventory. "
    "Given the query and the JSON list of devices below, return the ids of "
    "every device that matches the query's intent, ranked most relevant "
    "first.\n\n"
    "Respond with ONLY a JSON array of the matching integer ids — nothing "
    "else. No markdown, no code fences, no explanation. If nothing matches, "
    "respond with an empty array: []"
)


def semantic_search(query: str, hardware: list[dict]) -> list[int]:
    compact = [
        {"id": h["id"], "name": h["name"], "brand": h["brand"], "status": h["status"]}
        for h in hardware
    ]
    prompt = f"{_SEARCH_INSTRUCTIONS}\n\nQuery: {query}\n\nDevices: {json.dumps(compact)}"

    try:
        client = genai.Client()
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        text = response.text
    except Exception:
        logger.exception("Gemini semantic search request failed")
        return []

    ids = _parse_ids(text)

    valid_ids = {h["id"] for h in hardware}
    return [i for i in ids if i in valid_ids]


def _parse_ids(text: str | None) -> list[int]:
    if not text:
        return []

    cleaned = text.strip()
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("Gemini search response was not valid JSON: %r", text)
        return []

    if not isinstance(parsed, list) or not all(
        isinstance(item, int) and not isinstance(item, bool) for item in parsed
    ):
        logger.warning("Gemini search response was not a JSON array of ints: %r", text)
        return []

    return parsed
