"""
EduGenie AI - High Performance AI Notes Summarizer

Features:
- Processes the complete extracted document (no 15k-character truncation).
- Paragraph/sentence-aware chunking.
- Parallel chunk summarization to reduce wall-clock time.
- Hierarchical reduction for very large documents.
- Retry/backoff for transient API failures.
- Offline fallback when Gemini is unavailable.
"""

from typing import List, Callable, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import time

from ai.gemini_service import gemini_service
from config.prompts import SUMMARIZER_SYSTEM_PROMPT, SUMMARIZER_USER_PROMPT_TEMPLATE
from database.database import save_summary

# ~5k-8k tokens depending on language. Keeping requests bounded improves reliability.
CHUNK_SIZE = 24000
MAX_CHUNKS_PER_REDUCTION = 6
MAX_WORKERS = 4
MAX_RETRIES = 3


def _split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE) -> List[str]:
    """Split text at paragraph/sentence boundaries while preserving all content."""
    text = re.sub(r"\r\n?", "\n", text).strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    paragraphs = re.split(r"\n\s*\n", text)
    chunks, current = [], []

    def flush():
        if current:
            chunks.append("\n\n".join(current).strip())
            current.clear()

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        if len(paragraph) <= chunk_size:
            candidate = "\n\n".join(current + [paragraph])
            if len(candidate) <= chunk_size:
                current.append(paragraph)
            else:
                flush()
                current.append(paragraph)
            continue

        # Split oversized paragraphs by sentences, then hard-split unusually long sentences.
        sentences = re.split(r"(?<=[.!?。！？])\s+", paragraph)
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            while len(sentence) > chunk_size:
                room = chunk_size - len("\n\n".join(current)) - 2
                if room > 500:
                    current.append(sentence[:room].rstrip())
                    sentence = sentence[room:].lstrip()
                else:
                    flush()
                    chunks.append(sentence[:chunk_size])
                    sentence = sentence[chunk_size:]
            candidate = "\n\n".join(current + [sentence])
            if len(candidate) <= chunk_size:
                current.append(sentence)
            else:
                flush()
                current.append(sentence)
    flush()
    return chunks


def _call_with_retry(prompt: str, system_instruction: str, temperature: float) -> str:
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            return gemini_service.generate_text(
                prompt=prompt,
                system_instruction=system_instruction,
                temperature=temperature
            )
        except Exception as exc:
            last_error = exc
            if attempt < MAX_RETRIES - 1:
                time.sleep(1.5 * (2 ** attempt))
    raise RuntimeError(str(last_error))


def _summarize_chunk(chunk: str, mode: str, language: str, index: int, total: int) -> str:
    prompt = f"""Summarize document section {index} of {total} in "{mode}" mode in {language}.
This section belongs to a larger academic document. Preserve important definitions,
facts, formulas, examples, terminology, dates, relationships and conclusions.
Do not invent information. Make the result useful for exam revision.

STUDY MATERIAL:
\"\"\"
{chunk}
\"\"\"
"""
    return _call_with_retry(prompt, SUMMARIZER_SYSTEM_PROMPT, 0.25)


def _parallel_summarize(chunks: List[str], mode: str, language: str,
                        progress_callback: Optional[Callable[[int, int], None]] = None) -> List[str]:
    results = [None] * len(chunks)
    completed = 0
    with ThreadPoolExecutor(max_workers=min(MAX_WORKERS, len(chunks))) as executor:
        futures = {
            executor.submit(_summarize_chunk, chunk, mode, language, i + 1, len(chunks)): i
            for i, chunk in enumerate(chunks)
        }
        for future in as_completed(futures):
            idx = futures[future]
            results[idx] = future.result()
            completed += 1
            if progress_callback:
                progress_callback(completed, len(chunks))
    return results


def _reduce_summaries(summaries: List[str], mode: str, language: str) -> str:
    current = summaries
    while len(current) > 1:
        next_level = []
        for start in range(0, len(current), MAX_CHUNKS_PER_REDUCTION):
            batch = current[start:start + MAX_CHUNKS_PER_REDUCTION]
            combined = "\n\n--- SECTION SUMMARY ---\n\n".join(batch)
            prompt = f"""Create a faithful intermediate academic summary in "{mode}" mode in {language}
from the section summaries below. Remove repetition, but retain unique definitions,
formulas, examples, important facts and relationships. Do not invent facts.

SECTION SUMMARIES:
\"\"\"
{combined}
\"\"\"
"""
            next_level.append(_call_with_retry(prompt, SUMMARIZER_SYSTEM_PROMPT, 0.2))
        current = next_level
    return current[0] if current else ""


def generate_notes_summary(user_id: int, file_name: str, file_type: str,
                           mode: str, text: str, language: str = "English",
                           progress_callback: Optional[Callable[[int, int], None]] = None) -> str:
    """Summarize the complete extracted document."""
    clean_text = text.strip()
    if len(clean_text) < 15:
        raise ValueError("The document does not contain enough readable text.")

    if gemini_service.is_available():
        try:
            chunks = _split_into_chunks(clean_text)
            if len(chunks) == 1:
                prompt = SUMMARIZER_USER_PROMPT_TEMPLATE.format(
                    mode=mode, language=language, text=chunks[0]
                )
                summary_result = _call_with_retry(prompt, SUMMARIZER_SYSTEM_PROMPT, 0.3)
                if progress_callback:
                    progress_callback(1, 1)
            else:
                chunk_summaries = _parallel_summarize(
                    chunks, mode, language, progress_callback
                )
                summary_result = _reduce_summaries(chunk_summaries, mode, language)
        except Exception as exc:
            summary_result = _generate_fallback_summary(mode, file_name, clean_text)
            summary_result += f"\n\n> ⚠️ Live AI processing encountered an error, so EduGenie used its offline fallback. ({str(exc)[:180]})"
    else:
        summary_result = _generate_fallback_summary(mode, file_name, clean_text)

    # Store only a compact source preview; the summary remains the useful artifact.
    save_summary(
        user_id=user_id,
        file_name=file_name,
        file_type=file_type,
        mode=mode,
        original_text=clean_text[:2000],
        summary_text=summary_result
    )
    return summary_result


def _generate_fallback_summary(mode: str, file_name: str, text: str) -> str:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    # Sample across the whole document rather than only taking its beginning.
    if len(lines) > 12:
        positions = [round(i * (len(lines) - 1) / 11) for i in range(12)]
        sample = [lines[i] for i in positions]
    else:
        sample = lines
    bullet_list = "\n".join(
        f"- **Key Point {i+1}:** {item[:220]}" for i, item in enumerate(sample)
    )

    if mode == "Short Notes":
        return f"""# 📝 Short Notes: {file_name}

## 🎯 High-Yield Summary
Key material sampled across the complete document.

## 🔑 Core Concepts
{bullet_list}

## 📌 Revision Checklist
- Review definitions and terminology.
- Review formulas, examples and relationships.
- Practice questions based on the covered concepts.

*(EduGenie Offline Structured Summarizer)*"""
    if mode == "Exam Notes":
        return f"""# 🎓 High-Yield Exam Notes: {file_name}

## ⚠️ Important Areas
{bullet_list}

## ❓ Practice Prompts
1. Define the main concepts in the material.
2. Compare the major approaches or mechanisms.
3. Apply the relevant formulas or principles to an example.

*(EduGenie Offline Exam Preparation Engine)*"""
    if mode == "Bullet Points":
        return f"""# 📌 Summary in Bullet Points: {file_name}

{bullet_list}

*(EduGenie Offline Summarizer)*"""
    return f"""# 📑 Detailed Academic Summary: {file_name}

## Overview
The following points were sampled across the complete extracted document.

## Key Material
{bullet_list}

## Revision Guidance
Use the source document to expand each point and verify formulas, examples and details.

*(EduGenie Offline Detailed Analysis Engine)*"""
