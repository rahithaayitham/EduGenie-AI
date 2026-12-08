"""
EduGenie AI – Intelligent Academic Success Platform
Main Application Entrypoint
"""

import streamlit as st
from config.config import APP_NAME, APP_SUBTITLE, APP_TAGLINE, ASSETS_DIR
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import init_auth_session, is_authenticated, get_current_user, refresh_current_user

st.set_page_config(
    page_title=f"{APP_NAME} - {APP_SUBTITLE}",
    page_icon="🧞",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_styles()
init_auth_session()
render_sidebar_brand()

user = refresh_current_user() or get_current_user()

if is_authenticated() and user:
    # Authenticated Student Landing
    render_hero_banner(
        title=f"Welcome to {APP_NAME}, {user.get('name', 'Student')}!",
        subtitle="Your personalized AI-driven learning headquarters. Continue your roadmaps, test yourself with quizzes, or summarize lecture notes below.",
        icon="🧞"
    )

    st.markdown("### 🧭 Quick Navigation Portal")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="eg-card">
            <h4>📊 Dashboard</h4>
            <p style="font-size:12px; color:#94A3B8;">View overall analytics, streaks, XP progress, and active courses.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Dashboard", key="btn_nav_dash", use_container_width=True):
            st.switch_page("pages/2_Dashboard.py")

    with col2:
        st.markdown("""
        <div class="eg-card">
            <h4>🗺️ Learning Roadmap</h4>
            <p style="font-size:12px; color:#94A3B8;">Week-by-week structured curriculum with milestones & tasks.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Roadmap", key="btn_nav_rm", use_container_width=True):
            st.switch_page("pages/5_Learning_Roadmap.py")

    with col3:
        st.markdown("""
        <div class="eg-card">
            <h4>🤖 AI Study Chatbot</h4>
            <p style="font-size:12px; color:#94A3B8;">Interactive tutor answering academic questions with simple/detailed modes.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chat with AI", key="btn_nav_chat", use_container_width=True):
            st.switch_page("pages/11_AI_Chatbot.py")

    with col4:
        st.markdown("""
        <div class="eg-card">
            <h4>✍️ AI Quizzes</h4>
            <p style="font-size:12px; color:#94A3B8;">Generate custom MCQs, evaluate mastery, and earn bonus XP.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Take a Quiz", key="btn_nav_quiz", use_container_width=True):
            st.switch_page("pages/8_Quiz.py")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🛠️ Study Tools & Features")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("##### 📄 Notes Summarizer")
        st.caption("Upload PDF, DOCX, PPTX, or TXT for instant structured summaries.")
        if st.button("Summarize Notes", key="btn_nav_sum", use_container_width=True):
            st.switch_page("pages/12_Notes_Summarizer.py")
    with c2:
        st.markdown("##### 🗂️ Flashcard Generator")
        st.caption("Auto-generate interactive Q&A flashcards and review decks.")
        if st.button("Study Flashcards", key="btn_nav_flash", use_container_width=True):
            st.switch_page("pages/13_Flashcard_Generator.py")
    with c3:
        st.markdown("##### 📅 Study Planner")
        st.caption("Plan daily study sessions, assign deadlines, and track checklists.")
        if st.button("Study Planner", key="btn_nav_plan", use_container_width=True):
            st.switch_page("pages/6_Study_Planner.py")
    with c4:
        st.markdown("##### 🏆 Gamification")
        st.caption("Check XP levels, streak trophies, and unlockable badges.")
        if st.button("View Badges & XP", key="btn_nav_game", use_container_width=True):
            st.switch_page("pages/10_Gamification.py")

else:
    # Guest / Landing Page
    render_hero_banner(
        title=f"{APP_NAME}",
        subtitle=f"{APP_SUBTITLE} – {APP_TAGLINE}",
        icon="🧞"
    )

    col_h1, col_h2 = st.columns([3, 2])
    with col_h1:
        st.markdown("## Accelerate Your Academic Journey with AI")
        st.markdown("""
        **EduGenie AI** is your all-in-one personalized learning companion. Designed for diploma, undergraduate, and postgraduate students, EduGenie transforms complex academic material into structured, manageable, and engaging milestones.

        - 🗺️ **Personalized Roadmaps**: Custom-tailored multi-week learning paths based on your skill level and schedule.
        - 🤖 **Academic AI Tutor**: 24/7 intelligent study tutor explaining concepts from first principles.
        - 📄 **Multi-Format Notes Summarizer**: Extract and condense lecture slides, DOCX files, and PDFs into revision notes.
        - 🗂️ **Active Recall Flashcards**: Test and reinforce retention with interactive flipping cards.
        - ✍️ **Intelligent Quizzes**: Test understanding with adaptive difficulty and instant educational explanations.
        - 🏆 **Gamified Progress**: Earn XP, build continuous learning streaks, and unlock achievement badges.
        """)

        col_cta1, col_cta2 = st.columns(2)
        with col_cta1:
            if st.button("🚀 Get Started / Register", type="primary", use_container_width=True):
                st.switch_page("pages/1_Login_Register.py")
        with col_cta2:
            if st.button("🔑 Existing User? Log In", use_container_width=True):
                st.switch_page("pages/1_Login_Register.py")

    with col_h2:
        logo_path = ASSETS_DIR / "logo.png"
        if logo_path.exists():
            st.image(str(logo_path), use_container_width=True)

    st.markdown("---")
    st.markdown("### 🌟 Key Platform Modules")
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown("""
        <div class="eg-card">
            <h4>📚 Curriculum & Planning</h4>
            <p style="font-size:13px; color:#94A3B8;">Select courses, define weekly hours, generate comprehensive roadmaps, and organize daily tasks with the integrated Study Planner.</p>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown("""
        <div class="eg-card">
            <h4>🧠 Active Revision & AI</h4>
            <p style="font-size:13px; color:#94A3B8;">Interactive AI Chatbot, document summarization across PDF/DOCX/PPTX, and automatic flashcard creation for spaced repetition.</p>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown("""
        <div class="eg-card">
            <h4>📈 Analytics & Rewards</h4>
            <p style="font-size:13px; color:#94A3B8;">Real-time Plotly charts, quiz mastery radar, daily learning streaks, XP progression, and 6 unlockable academic badges.</p>
        </div>
        """, unsafe_allow_html=True)
