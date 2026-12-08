"""
EduGenie AI - Academic Study Chatbot Engine
Manages chat context, follow-ups, concise vs detailed response modes, and SQLite persistence.
"""

from typing import List, Dict, Any, Optional
from ai.gemini_service import gemini_service
from config.prompts import CHATBOT_SYSTEM_PROMPT
from database.database import save_chat_message, get_chat_history, award_xp
from config.config import XP_RULES

def ask_study_chatbot(user_id: int, user_query: str, subject_context: Optional[str] = None,
                      detailed_mode: bool = False, session_id: str = "default") -> str:
    """
    Sends student query to the AI Study Chatbot with conversation history and returns assistant response.
    Saves both query and response to SQLite.
    """
    # 1. Save user query to SQLite
    save_chat_message(user_id=user_id, role="user", message=user_query, session_id=session_id)

    # 2. Fetch past conversation history for session context (last 8 messages for token economy)
    history = get_chat_history(user_id=user_id, session_id=session_id, limit=8)

    # 3. Construct prompt
    mode_instruction = (
        "Provide a comprehensive, in-depth academic explanation with step-by-step mathematical/code examples and theoretical derivations."
        if detailed_mode else
        "Provide a concise, high-yield explanation in 2-3 short paragraphs with 1 clear, intuitive real-world example."
    )

    context_str = f"Academic Context / Subject: {subject_context}\n" if subject_context else ""

    history_str = ""
    for msg in history[:-1]:  # exclude the latest user message which we will append explicitly
        role_label = "Student" if msg["role"] == "user" else "EduGenie AI"
        history_str += f"{role_label}: {msg['message']}\n"

    full_prompt = f"""{context_str}Response Mode: {mode_instruction}

Conversation History:
{history_str}
Student: {user_query}
EduGenie AI:"""

    # 4. Generate response using centralized Gemini service or fallback
    if gemini_service.is_available():
        try:
            response_text = gemini_service.generate_text(
                prompt=full_prompt,
                system_instruction=CHATBOT_SYSTEM_PROMPT,
                temperature=0.4
            )
        except Exception as e:
            response_text = _generate_fallback_academic_answer(user_query, subject_context, detailed_mode)
    else:
        response_text = _generate_fallback_academic_answer(user_query, subject_context, detailed_mode)

    # 5. Save assistant response to SQLite & award XP
    save_chat_message(user_id=user_id, role="assistant", message=response_text, session_id=session_id)
    award_xp(user_id, XP_RULES["ai_chatbot_query"])

    return response_text

def _generate_fallback_academic_answer(query: str, subject: Optional[str], detailed: bool) -> str:
    """Provides high-quality academic response when Gemini is offline or unconfigured."""
    q_lower = query.lower()
    subject_prefix = f"In **{subject}**, " if subject else ""

    if "supervised" in q_lower:
        return f"""{subject_prefix}**Supervised Learning** is a category of machine learning where algorithms learn from labeled training datasets. Each training instance consists of input features paired with a known ground-truth output (target label).

**Core Concept:**
The model infers a mapping function $f(X) = Y$ to accurately predict outcomes for unseen data.

**Key Examples:**
1. **Classification:** Spam filtering (Classifying email as Spam or Not Spam).
2. **Regression:** Housing price prediction based on square footage and location.

*(💡 To enable live dynamic AI tutor responses, add your `GEMINI_API_KEY` in Settings or `.env`)*"""
    elif "unsupervised" in q_lower:
        return f"""{subject_prefix}**Unsupervised Learning** discovers hidden patterns, groupings, or intrinsic structures in unlabelled datasets without human supervision.

**Common Algorithms:**
- **Clustering:** K-Means, DBSCAN, Hierarchical Clustering.
- **Dimensionality Reduction:** PCA (Principal Component Analysis), t-SNE.

*(💡 Live AI response available when `GEMINI_API_KEY` is configured.)*"""
    else:
        detail_text = "\n\n**Detailed Breakdown:**\n- Foundations and definitions\n- Key mathematical or logical principles\n- Practical application in modern industry." if detailed else ""
        return f"""{subject_prefix}Regarding **"{query}"**:

In academic study, understanding this concept involves breaking it down into fundamental principles, understanding its core mathematical or logical structure, and testing it with practical examples.{detail_text}

**Suggested Next Step:**
Review your active roadmap subtopics or generate customized flashcards on this topic to test active recall!

*(💡 Configured with EduGenie Offline Learning Engine. Add your `GEMINI_API_KEY` in Settings to enable real-time Gemini chat!)*"""
