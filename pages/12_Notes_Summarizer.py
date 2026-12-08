"""
EduGenie AI - AI Document & Notes Summarizer
"""

import streamlit as st
from config.config import APP_NAME, SUMMARY_MODES, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_user_summaries, delete_summary
from notes.readers import extract_text_from_uploaded_file
from ai.summarizer import generate_notes_summary

st.set_page_config(
    page_title=f"Notes Summarizer - {APP_NAME}",
    page_icon="📄",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="AI Academic Notes Summarizer",
    subtitle="Upload lecture slides, research papers, or syllabus documents to extract and condense key concepts.",
    icon="📄"
)

tab_summarize, tab_history = st.tabs(["✨ Summarize Notes", "📜 Summary Library"])

with tab_summarize:
    input_method = st.radio("Choose Input Method:", ["📁 Upload Document (PDF, DOCX, PPTX, TXT)", "✍️ Paste Study Notes / Text"], horizontal=True)

    extracted_text = ""
    file_name = "Pasted Notes"
    file_type = "TXT"

    if "Upload Document" in input_method:
        uploaded_file = st.file_uploader(
            "Upload Academic File (PDF, DOCX, PPTX, TXT):",
            type=["pdf", "docx", "pptx", "txt", "md"],
            help="Upload syllabus, lecture slides, research papers, or textbook chapters. Files up to 2 GB are accepted. Large documents are processed in AI chunks so the whole document is considered."
        )
        if uploaded_file:
            file_size_mb = uploaded_file.size / (1024 * 1024)
            st.info(f"📦 File size: {file_size_mb:.1f} MB • Large files are processed section-by-section to avoid AI token limits.")
            file_name = uploaded_file.name
            with st.spinner("🔍 Extracting readable text and preserving formatting..."):
                ok, res_text, detected_type = extract_text_from_uploaded_file(uploaded_file.name, uploaded_file.getvalue())
                if ok:
                    extracted_text = res_text
                    file_type = detected_type
                    st.success(f"✅ Successfully extracted {len(extracted_text.split())} words from **{file_name}** ({file_type})!")
                    with st.expander("👁️ View Extracted Raw Text Preview", expanded=False):
                        st.text_area("Extracted Text", value=extracted_text[:3000], height=200, disabled=True)
                else:
                    st.error(f"❌ {res_text}")
    else:
        pasted_input = st.text_area(
            "Paste your notes, lecture transcript, or textbook excerpt here:",
            height=220,
            placeholder="e.g. Paste machine learning notes or mathematical definitions..."
        )
        if pasted_input and len(pasted_input.strip()) >= 15:
            extracted_text = pasted_input.strip()
            file_name = "Pasted Note Snippet"
            file_type = "TXT"

    st.markdown("---")
    st.markdown("### Select Summary Mode & Preferences")

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        chosen_mode = st.selectbox("Summary Mode:", options=SUMMARY_MODES, index=0)
    with col_m2:
        lang_idx = SUPPORTED_LANGUAGES.index(user.get("preferred_language", "English")) if user.get("preferred_language") in SUPPORTED_LANGUAGES else 0
        chosen_lang = st.selectbox("Summary Output Language:", options=SUPPORTED_LANGUAGES, index=lang_idx)

    generate_btn = st.button("🚀 Generate AI Summary", type="primary", use_container_width=True)

    if generate_btn:
        if not extracted_text or len(extracted_text.strip()) < 15:
            st.error("Please upload a valid file or paste study notes (minimum 15 characters).")
        else:
            # Large documents are chunked internally; no artificial 15,000-character cutoff.
            estimated_chunks = max(1, (len(extracted_text) + 23999) // 24000)
            if estimated_chunks > 1:
                st.info(
                    f"📚 Large document detected: about **{estimated_chunks} sections** will be "
                    "processed and merged. The complete extracted text is considered."
                )
            with st.spinner(f"🧠 Processing the complete document with EduGenie AI ({chosen_mode})..."):
                summary_output = generate_notes_summary(
                    user_id=user_id,
                    file_name=file_name,
                    file_type=file_type,
                    mode=chosen_mode,
                    text=extracted_text,
                    language=chosen_lang
                )
                st.session_state["latest_summary_output"] = summary_output
                st.session_state["latest_summary_name"] = file_name
                st.success("🎉 Summary generated and saved to your library! (+25 XP)")

    if "latest_summary_output" in st.session_state:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📋 Generated Summary")
        st.markdown(f"""
        <div class="eg-card">
            {st.session_state['latest_summary_output']}
        </div>
        """, unsafe_allow_html=True)

        col_d1, col_d2 = st.columns([1, 4])
        with col_d1:
            st.download_button(
                label="📥 Download Markdown",
                data=st.session_state["latest_summary_output"],
                file_name=f"{file_name}_summary.md",
                mime="text/markdown",
                use_container_width=True
            )

with tab_history:
    st.markdown("### 📚 Saved Summary Library")
    summaries = get_user_summaries(user_id)

    if not summaries:
        st.info("No saved summaries found. Upload study materials above to build your summary library!")
    else:
        for s in summaries:
            s_id = s["id"]
            with st.expander(f"📄 {s['file_name']} ({s['mode']} • {s['file_type']} • {s['created_at'][:10]})"):
                st.markdown(s["summary_text"])
                col_del, col_down = st.columns([1, 1])
                with col_del:
                    if st.button("🗑️ Delete Summary", key=f"del_sum_{s_id}"):
                        delete_summary(s_id, user_id)
                        st.success("Summary deleted.")
                        st.rerun()
                with col_down:
                    st.download_button(
                        label="📥 Export as .MD",
                        data=s["summary_text"],
                        file_name=f"{s['file_name']}_summary.md",
                        mime="text/markdown",
                        key=f"down_sum_{s_id}"
                    )
