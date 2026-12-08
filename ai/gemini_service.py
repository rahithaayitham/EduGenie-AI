"""
EduGenie AI - Centralized Gemini AI Service
Single unified point of contact for all AI features using the Google GenAI SDK and Gemini Interactions API.
Enforces token efficiency, request caching, JSON validation, and offline resilience.
"""

import os
import re
import json
import logging
from typing import Optional, Dict, Any, List, Union
from collections import OrderedDict
from dotenv import load_dotenv
from config.config import BASE_DIR, GEMINI_MODEL

# Load .env variables
load_dotenv(BASE_DIR / ".env", override=True)

logger = logging.getLogger("EduGenie_AI")

# Centralized in-memory response cache to prevent redundant API calls
_RESPONSE_CACHE: "OrderedDict[str, str]" = OrderedDict()
_CACHE_MAX_ENTRIES = 128

class GeminiService:
    """Centralized client singleton for Gemini API interactions."""
    _instance = None
    _client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GeminiService, cls).__new__(cls)
            cls._instance._init_client()
        return cls._instance

    def _init_client(self) -> None:
        """Initializes the google.genai Client using GEMINI_API_KEY."""
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if api_key and api_key not in {"your_gemini_api_key_here", "YOUR_GEMINI_API_KEY", "...ILIg"}:
            try:
                from google import genai
                self._client = genai.Client(api_key=api_key)
                logger.info("Google GenAI client initialized successfully.")
            except Exception as e:
                logger.warning(f"Failed to initialize Google GenAI client: {e}")
                self._client = None
        else:
            self._client = None

    def is_available(self) -> bool:
        """Returns True if the Gemini client is configured with a valid key."""
        # Refresh key in case user added it to .env or os.environ at runtime
        if self._client is None:
            load_dotenv(BASE_DIR / ".env", override=True)
            api_key = os.getenv("GEMINI_API_KEY", "").strip()
            if api_key and api_key not in {"your_gemini_api_key_here", "YOUR_GEMINI_API_KEY", "...ILIg"}:
                self._init_client()
        return self._client is not None

    def _create_interaction(self, prompt: str, system_instruction: Optional[str] = None,
                            response_format: Optional[Dict[str, Any]] = None):
        """Create a Gemini Interaction using the current recommended API."""
        if not self.is_available():
            raise RuntimeError("GEMINI_API_KEY is not configured in .env. Please set your API key in Settings or .env.")

        kwargs: Dict[str, Any] = {
            "model": GEMINI_MODEL,
            "input": prompt,
            "generation_config": {"thinking_level": "low"},
            "store": False,
        }
        if system_instruction:
            kwargs["system_instruction"] = system_instruction
        if response_format:
            kwargs["response_format"] = response_format

        return self._client.interactions.create(**kwargs)

    def extract_text_from_pdf(self, file_bytes: bytes) -> str:
        """Extract text from a PDF using Gemini multimodal document understanding.
        This is used as an OCR fallback for scanned/image-only PDFs, so users do not
        need to install a separate OCR executable when Gemini is configured.
        """
        if not self.is_available():
            raise RuntimeError("Gemini is not configured. Add GEMINI_API_KEY in Settings.")
        import tempfile
        from pathlib import Path
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(file_bytes)
                temp_path = tmp.name
            uploaded = self._client.files.upload(file=temp_path)
            prompt = (
                "Extract ALL readable text from this PDF, including headings, paragraphs, "
                "lists, tables, formulas, labels and captions. Preserve the reading order. "
                "Do not summarize, omit pages, or invent text. Return only the extracted "
                "text. This is an OCR/transcription task for study notes."
            )
            response = self._client.models.generate_content(
                model=GEMINI_MODEL, contents=[uploaded, prompt]
            )
            text = getattr(response, "text", "") or ""
            if not text.strip():
                raise RuntimeError("Gemini returned no readable text from the PDF.")
            return text.strip()
        finally:
            if temp_path:
                try:
                    Path(temp_path).unlink(missing_ok=True)
                except Exception:
                    pass

    def generate_text(self, prompt: str, system_instruction: Optional[str] = None,
                      temperature: float = 0.5) -> str:
        """
        Generates text through Gemini's Interactions API.

        The temperature argument is retained for backwards compatibility with
        existing EduGenie callers; Gemini 3.x now uses thinking_level instead.
        """
        cache_key = f"text_{hash(prompt)}_{hash(system_instruction)}"
        if cache_key in _RESPONSE_CACHE:
            value = _RESPONSE_CACHE.pop(cache_key)
            _RESPONSE_CACHE[cache_key] = value
            return value

        try:
            interaction = self._create_interaction(
                prompt=prompt,
                system_instruction=system_instruction
            )
            text_result = getattr(interaction, "output_text", "") or ""
            if not text_result:
                raise RuntimeError("Gemini returned an empty response.")
            _RESPONSE_CACHE[cache_key] = text_result
            _RESPONSE_CACHE.move_to_end(cache_key)
            if len(_RESPONSE_CACHE) > _CACHE_MAX_ENTRIES:
                _RESPONSE_CACHE.popitem(last=False)
            return text_result
        except Exception as e:
            logger.error(f"Gemini generate_text error: {e}")
            raise RuntimeError(f"AI Service Error: {str(e)}")

    def generate_json(self, prompt: str, system_instruction: Optional[str] = None,
                      temperature: float = 0.2) -> Union[Dict[str, Any], List[Any]]:
        """
        Generates structured JSON through the Interactions API and parses it.
        """
        cache_key = f"json_{hash(prompt)}_{hash(system_instruction)}"
        if cache_key in _RESPONSE_CACHE:
            try:
                value = _RESPONSE_CACHE.pop(cache_key)
                _RESPONSE_CACHE[cache_key] = value
                return json.loads(value)
            except Exception:
                pass

        try:
            interaction = self._create_interaction(
                prompt=prompt,
                system_instruction=system_instruction,
                response_format={
                    "type": "text",
                    "mime_type": "application/json"
                }
            )
            raw_text = getattr(interaction, "output_text", "") or "{}"
            parsed = self._clean_and_parse_json(raw_text)
            _RESPONSE_CACHE[cache_key] = json.dumps(parsed)
            _RESPONSE_CACHE.move_to_end(cache_key)
            if len(_RESPONSE_CACHE) > _CACHE_MAX_ENTRIES:
                _RESPONSE_CACHE.popitem(last=False)
            return parsed
        except Exception as e:
            logger.error(f"Gemini generate_json error: {e}")
            raise RuntimeError(f"AI JSON Generation Failed: {str(e)}")

    @staticmethod
    def _clean_and_parse_json(raw_str: str) -> Union[Dict[str, Any], List[Any]]:
        """
        Robust JSON extractor that strips markdown ticks (```json ... ```),
        fixes trailing commas, and extracts valid JSON objects/arrays.
        """
        cleaned = raw_str.strip()

        # Remove markdown code fences if present
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

        # Attempt direct parse first
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Try to find outer {} or [] boundaries
        first_bracket = min(
            (cleaned.find("[") if "[" in cleaned else len(cleaned)),
            (cleaned.find("{") if "{" in cleaned else len(cleaned))
        )
        if first_bracket < len(cleaned):
            cleaned = cleaned[first_bracket:]

        last_brace = max(cleaned.rfind("]"), cleaned.rfind("}"))
        if last_brace != -1:
            cleaned = cleaned[:last_brace + 1]

        # Fix trailing commas before closing braces/brackets
        cleaned = re.sub(r",\s*([\]}])", r"\1", cleaned)

        return json.loads(cleaned)

# Central singleton instance
gemini_service = GeminiService()
