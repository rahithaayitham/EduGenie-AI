"""
Unit Tests for Centralized Gemini Service and JSON Parsing
"""

import pytest
import json
from ai.gemini_service import GeminiService

def test_json_cleaner_and_parser():
    service = GeminiService()

    # 1. Standard clean JSON
    valid_json = '{"name": "EduGenie", "score": 95}'
    assert service._clean_and_parse_json(valid_json) == {"name": "EduGenie", "score": 95}

    # 2. JSON wrapped in markdown code fence ```json ... ```
    wrapped_json = '```json\n{\n  "course": "AI & ML",\n  "weeks": [1, 2, 3]\n}\n```'
    parsed = service._clean_and_parse_json(wrapped_json)
    assert parsed["course"] == "AI & ML"
    assert parsed["weeks"] == [1, 2, 3]

    # 3. JSON array with markdown fences
    array_json = '```json\n[{"q": "What is AI?", "a": "Artificial Intelligence"}]\n```'
    parsed_arr = service._clean_and_parse_json(array_json)
    assert isinstance(parsed_arr, list)
    assert parsed_arr[0]["q"] == "What is AI?"

    # 4. JSON with leading/trailing text and trailing commas
    dirty_json = 'Here is the generated output:\n{"topic": "Regression", "questions": ["Q1", "Q2",],}\nHope this helps!'
    parsed_dirty = service._clean_and_parse_json(dirty_json)
    assert parsed_dirty["topic"] == "Regression"
    assert parsed_dirty["questions"] == ["Q1", "Q2"]

def test_gemini_availability_and_error_handling():
    service = GeminiService()
    # If no key set, generate_text should raise a clean RuntimeError rather than crashing
    if not service.is_available():
        with pytest.raises(RuntimeError) as exc_info:
            service.generate_text("Hello")
        assert "GEMINI_API_KEY is not configured" in str(exc_info.value)
