"""
EduGenie AI - AI Academic Study Chatbot
"""

import streamlit as st
from config.config import APP_NAME
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_chat_history, clear_chat_history, get_latest_roadmap
from ai.chatbot import ask_study_chatbot
from ai.gemini_service import gemini_service

st.set_page_config(
    page_title=f"AI Study Chatbot - {APP_NAME}",
    page_icon="🤖",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="Academic AI Study Tutor",
    subtitle="Ask questions about any academic topic, explore follow-ups, and receive clear conceptual breakdowns.",
    icon="🤖"
)

# Chat Controls in Expander / Top Bar
col_opt1, col_opt2, col_opt3 = st.columns([2, 2, 1])

latest_rm = get_latest_roadmap(user_id)
default_subject = user.get("current_topic") or (latest_rm["topic"] if latest_rm else "General Computer Science")

with col_opt1:
    subject_context = st.text_input("🎯 Subject Context", value=default_subject, help="Provide current course or exam unit for targeted answers")

with col_opt2:
    detailed_mode = st.toggle("🔍 Detailed Explanation Mode", value=False, help="Enable for deep mathematical proofs, code examples, and thorough breakdowns")

with col_opt3:
    if st.button("🗑️ Clear History", use_container_width=True):
        clear_chat_history(user_id=user_id)
        st.success("Chat history cleared.")
        st.rerun()

st.markdown("---")

# Render Past Chat History from SQLite
chat_history = get_chat_history(user_id=user_id, limit=50)

if not chat_history:
    with st.chat_message("assistant", avatar="🧞"):
        st.markdown(f"Hello **{user.get('name', 'Student')}**! I am your **EduGenie AI Study Companion**.\n\nAsk me anything about **{subject_context}** or any academic concept you're preparing for!")

for msg in chat_history:
    role = msg["role"]
    avatar = "👤" if role == "user" else "🧞"
    with st.chat_message(role, avatar=avatar):
        st.markdown(msg["message"])

# Chat Input Box
user_prompt = st.chat_input("Type your academic question or ask for a concept clarification...")

if user_prompt:
    # Display user query immediately
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_prompt)

    # Generate and display assistant response
    with st.chat_message("assistant", avatar="🧞"):
        with st.spinner("🧠 Thinking & formulating academic explanation..."):
            response = ask_study_chatbot(
                user_id=user_id,
                user_query=user_prompt,
                subject_context=subject_context,
                detailed_mode=detailed_mode
            )
            st.markdown(response)
    st.rerun()
