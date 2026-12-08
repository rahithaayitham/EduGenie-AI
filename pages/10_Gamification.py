"""
EduGenie AI - Gamification, Badges & XP Hub
"""

import streamlit as st
from config.config import APP_NAME, BADGES, LEVEL_THRESHOLDS, XP_RULES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_gamification
from dashboard.gamification import render_gamification_header, render_badges_grid

st.set_page_config(
    page_title=f"Gamification & Badges - {APP_NAME}",
    page_icon="🏆",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]
gamification = get_gamification(user_id)

render_hero_banner(
    title="Gamification & Academic Badges",
    subtitle="Level up your study routine, maintain consecutive daily streaks, and unlock achievement badges.",
    icon="🏆"
)

# Gamification status bar
render_gamification_header(gamification)

st.markdown("<br>", unsafe_allow_html=True)

tab_badges, tab_levels, tab_rules = st.tabs(["🎖️ Academic Badges", "📈 Level Progression", "⭐ How to Earn XP"])

with tab_badges:
    st.markdown("### Achievement Showcase")
    unlocked = gamification.get("badges", ["first_step"])
    render_badges_grid(unlocked)

with tab_levels:
    st.markdown("### Academic Rank Hierarchy")
    current_xp = gamification.get("total_xp", 0)
    current_level = gamification.get("level", 1)

    for lvl, threshold, title in LEVEL_THRESHOLDS:
        is_reached = current_xp >= threshold
        status_icon = "✅ Reached" if is_reached else f"🔒 Requires {threshold:,} XP"
        card_style = "border-left: 4px solid #10B981;" if is_reached else "border-left: 4px solid #334155; opacity: 0.75;"

        st.markdown(f"""
        <div class="eg-card" style="{card_style}">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h4 style="margin:0; color:#F8FAFC;">Level {lvl}: {title}</h4>
                    <div style="font-size:12px; color:#94A3B8; margin-top:2px;">Threshold: {threshold:,} XP</div>
                </div>
                <div style="font-weight:700; font-size:14px; color:{'#10B981' if is_reached else '#94A3B8'};">
                    {status_icon}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab_rules:
    st.markdown("### XP Reward Structure")
    st.markdown("Boost your rank by actively engaging with study tools:")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        - 📅 **Daily Platform Login:** +{XP_RULES['login_daily']} XP
        - ✍️ **Quiz Completion:** +{XP_RULES['quiz_completed']} XP
        - 🎯 **Quiz High Score (>=80%):** +{XP_RULES['quiz_high_score']} XP Bonus
        - 🌟 **Quiz Perfect Score (100%):** +{XP_RULES['quiz_perfect_score']} XP Bonus
        """)
    with c2:
        st.markdown(f"""
        - 🗺️ **Roadmap Task Completed:** +{XP_RULES['roadmap_task_completed']} XP
        - 📄 **Notes Summary Generated:** +{XP_RULES['summary_created']} XP
        - 🗂️ **Flashcard Deck Review:** +{XP_RULES['flashcard_review_deck']} XP
        - 📖 **AI Educational Lesson Studied:** +{XP_RULES['ai_content_studied']} XP
        - 🤖 **AI Study Chatbot Query:** +{XP_RULES['ai_chatbot_query']} XP
        """)
