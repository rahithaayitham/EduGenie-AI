"""
EduGenie AI - AI Flashcard Generator & Interactive Study Deck
"""

import streamlit as st
from config.config import APP_NAME, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import (
    get_flashcards, get_flashcard_decks, update_flashcard_mastery, delete_flashcard, get_latest_roadmap
)
from notes.readers import extract_text_from_uploaded_file
from flashcards.generator import create_and_store_deck

st.set_page_config(
    page_title=f"Flashcard Generator - {APP_NAME}",
    page_icon="🗂️",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="AI Academic Flashcards & Active Recall",
    subtitle="Generate targeted Question & Answer revision cards from notes to master definitions and equations.",
    icon="🗂️"
)

tab_study, tab_generate, tab_library = st.tabs(["🧠 Interactive Study Mode", "⚡ Generate Flashcards", "📚 Deck Library"])

with tab_generate:
    st.markdown("### Create New Flashcard Deck")

    latest_rm = get_latest_roadmap(user_id)
    default_topic = user.get("current_topic") or (latest_rm["topic"] if latest_rm else "Machine Learning Fundamentals")

    input_mode = st.radio("Source Material:", ["✍️ Paste Study Notes / Text", "📁 Upload Document (PDF, DOCX, PPTX, TXT)"], horizontal=True)

    source_text = ""
    if "Paste" in input_mode:
        source_text = st.text_area(
            "Paste your notes or textbook text below:",
            height=200,
            placeholder="e.g. Supervised learning algorithms learn from labeled data. Common examples include linear regression and SVM..."
        )
    else:
        up_file = st.file_uploader("Upload study document:", type=["pdf", "docx", "pptx", "txt", "md"])
        if up_file:
            ok, txt, _ = extract_text_from_uploaded_file(up_file.name, up_file.getvalue())
            if ok:
                source_text = txt
                st.success(f"Extracted {len(txt.split())} words from **{up_file.name}**.")
            else:
                st.error(f"Failed to read file: {txt}")

    with st.form("create_flashcards_form"):
        col1, col2 = st.columns(2)
        with col1:
            deck_name = st.text_input("Deck Name", value=f"{default_topic} - Core Terms")
            card_topic = st.text_input("Topic Context", value=default_topic)
        with col2:
            num_cards = st.slider("Number of Flashcards", min_value=3, max_value=15, value=5)
            lang_idx = SUPPORTED_LANGUAGES.index(user.get("preferred_language", "English")) if user.get("preferred_language") in SUPPORTED_LANGUAGES else 0
            deck_lang = st.selectbox("Language", options=SUPPORTED_LANGUAGES, index=lang_idx)

        submit_cards = st.form_submit_button("🚀 Generate & Save Flashcards", type="primary", use_container_width=True)

        if submit_cards:
            if not source_text or len(source_text.strip()) < 15:
                st.error("Please provide at least 15 characters of study notes to generate flashcards.")
            else:
                with st.spinner("🧠 Synthesizing conceptual flashcards with EduGenie AI..."):
                    created_count = create_and_store_deck(
                        user_id=user_id,
                        deck_name=deck_name.strip(),
                        topic=card_topic.strip(),
                        text_source=source_text.strip(),
                        num_cards=num_cards,
                        language=deck_lang
                    )
                    st.success(f"🎉 Created and saved {created_count} flashcards in deck '{deck_name}'! (+20 XP)")
                    st.rerun()

with tab_study:
    st.markdown("### Active Recall Review Session")

    decks = get_flashcard_decks(user_id)
    if not decks:
        st.info("No flashcard decks available yet. Switch to the **'Generate Flashcards'** tab to create your first deck!")
    else:
        selected_deck = st.selectbox("Choose Deck to Study:", options=["All Cards"] + decks)
        cards = get_flashcards(user_id, None if selected_deck == "All Cards" else selected_deck)

        if not cards:
            st.info("No flashcards found in this deck.")
        else:
            # Session State for Card Index and Reveal
            if "fc_index" not in st.session_state:
                st.session_state.fc_index = 0
            if "fc_revealed" not in st.session_state:
                st.session_state.fc_revealed = False

            # Bound check
            if st.session_state.fc_index >= len(cards):
                st.session_state.fc_index = 0

            curr_card = cards[st.session_state.fc_index]
            total_cards = len(cards)
            card_num = st.session_state.fc_index + 1

            # Progress bar
            st.markdown(f"**Card {card_num} of {total_cards}** &nbsp;•&nbsp; Deck: `{curr_card.get('deck_name', 'General')}` &nbsp;•&nbsp; Topic: `{curr_card.get('topic', '')}`")
            st.progress(card_num / total_cards)

            # Interactive Flashcard Card Box
            mastery_color = {
                "Learning": "#F59E0B",
                "Reviewing": "#06B6D4",
                "Mastered": "#10B981"
            }.get(curr_card.get("mastery_level", "Learning"), "#94A3B8")

            st.markdown(f"""
            <div class="eg-flashcard-box">
                <div style="font-size:12px; font-weight:700; color:#94A3B8; text-transform:uppercase; margin-bottom:12px;">
                    QUESTION
                </div>
                <div style="font-size:20px; font-weight:600; color:#F8FAFC; line-height:1.5; margin-bottom:16px;">
                    {curr_card['question']}
                </div>
                <div style="margin-top:8px;">
                    <span class="eg-chip eg-chip-primary">Difficulty: {curr_card.get('difficulty', 'Medium')}</span>
                    <span class="eg-chip" style="background:rgba(255,255,255,0.05); color:{mastery_color}; border:1px solid {mastery_color};">Status: {curr_card.get('mastery_level', 'Learning')}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Flip / Reveal Toggle
            col_rev1, col_rev2 = st.columns([1, 1])
            with col_rev1:
                if st.button("🔄 Flip Card / Reveal Answer", type="primary", use_container_width=True):
                    st.session_state.fc_revealed = not st.session_state.fc_revealed
                    st.rerun()

            if st.session_state.fc_revealed:
                st.markdown(f"""
                <div class="eg-card" style="border-left: 4px solid #10B981; background: #0F1D2F;">
                    <div style="font-size:12px; font-weight:700; color:#10B981; text-transform:uppercase; margin-bottom:6px;">ANSWER & EXPLANATION</div>
                    <div style="font-size:16px; color:#F8FAFC; line-height:1.5;">{curr_card['answer']}</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("##### Rate Your Recall:")
                col_r1, col_r2, col_r3 = st.columns(3)
                with col_r1:
                    if st.button("🔴 Needs Practice (Learning)", use_container_width=True):
                        update_flashcard_mastery(curr_card["id"], user_id, "Learning")
                        st.session_state.fc_revealed = False
                        st.session_state.fc_index = (st.session_state.fc_index + 1) % total_cards
                        st.rerun()
                with col_r2:
                    if st.button("🟡 Good Recall (Reviewing)", use_container_width=True):
                        update_flashcard_mastery(curr_card["id"], user_id, "Reviewing")
                        st.session_state.fc_revealed = False
                        st.session_state.fc_index = (st.session_state.fc_index + 1) % total_cards
                        st.rerun()
                with col_r3:
                    if st.button("🟢 Mastered (+15 XP)", use_container_width=True):
                        update_flashcard_mastery(curr_card["id"], user_id, "Mastered")
                        st.session_state.fc_revealed = False
                        st.session_state.fc_index = (st.session_state.fc_index + 1) % total_cards
                        st.rerun()

            # Navigation buttons
            st.markdown("<br>", unsafe_allow_html=True)
            col_nav1, col_nav2, col_nav3 = st.columns([1, 1, 1])
            with col_nav1:
                if st.button("⬅️ Previous Card", use_container_width=True):
                    st.session_state.fc_revealed = False
                    st.session_state.fc_index = (st.session_state.fc_index - 1) % total_cards
                    st.rerun()
            with col_nav2:
                if st.button("🔀 Reset to First", use_container_width=True):
                    st.session_state.fc_revealed = False
                    st.session_state.fc_index = 0
                    st.rerun()
            with col_nav3:
                if st.button("Next Card ➡️", use_container_width=True):
                    st.session_state.fc_revealed = False
                    st.session_state.fc_index = (st.session_state.fc_index + 1) % total_cards
                    st.rerun()

with tab_library:
    st.markdown("### 📚 All Flashcards")
    all_cards = get_flashcards(user_id)
    if not all_cards:
        st.info("No flashcards found.")
    else:
        st.write(f"Total Cards: **{len(all_cards)}**")
        for card in all_cards:
            c_id = card["id"]
            with st.expander(f"🗂️ [{card.get('deck_name', 'Deck')}] {card['question']}"):
                st.markdown(f"**Answer:** {card['answer']}")
                st.markdown(f"**Mastery:** `{card.get('mastery_level')}` | **Reviews:** {card.get('review_count', 0)}")
                if st.button("🗑️ Delete Card", key=f"del_card_{c_id}"):
                    delete_flashcard(c_id, user_id)
                    st.success("Flashcard removed.")
                    st.rerun()
