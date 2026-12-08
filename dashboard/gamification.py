"""
EduGenie AI - Gamification Helper
Provides formatting and UI components for XP badges, level progression, and streaks.
"""

from typing import List, Dict, Any
import streamlit as st
from config.config import BADGES, LEVEL_THRESHOLDS

def render_gamification_header(gamification_data: Dict[str, Any]) -> None:
    """Renders a top gamification status bar with XP, Level, and Streak."""
    total_xp = gamification_data.get("total_xp", 0)
    level = gamification_data.get("level", 1)
    streak_days = gamification_data.get("streak_days", 1)

    # Current Level title
    level_title = "Novice Scholar"
    next_level_xp = 100
    for lvl, threshold, title in LEVEL_THRESHOLDS:
        if lvl == level:
            level_title = title
    for lvl, threshold, _ in LEVEL_THRESHOLDS:
        if lvl == level + 1:
            next_level_xp = threshold
            break

    # Progress to next level
    prev_threshold = 0
    for lvl, threshold, _ in LEVEL_THRESHOLDS:
        if lvl == level:
            prev_threshold = threshold

    xp_in_level = max(0, total_xp - prev_threshold)
    xp_needed_for_next = max(1, next_level_xp - prev_threshold)
    level_pct = min(100.0, max(0.0, (xp_in_level / xp_needed_for_next) * 100))

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.metric(label="🏆 Total XP", value=f"{total_xp:,} XP", delta=f"Level {level}: {level_title}")
    with col2:
        st.metric(label="🔥 Active Streak", value=f"{streak_days} Days", delta="Daily Bonus Active" if streak_days > 1 else "Start your streak")
    with col3:
        st.metric(label="⭐ Next Milestone", value=f"{next_level_xp:,} XP", delta=f"{int(level_pct)}% completed")

    st.progress(level_pct / 100.0)

def render_badges_grid(unlocked_badge_ids: List[str]) -> None:
    """Renders all badges showing unlocked status vs locked status with criteria."""
    cols = st.columns(3)
    idx = 0
    for badge_id, badge in BADGES.items():
        is_unlocked = badge_id in unlocked_badge_ids
        col = cols[idx % 3]
        idx += 1

        with col:
            status_style = "border: 1px solid #10B981; background: rgba(16, 185, 129, 0.1);" if is_unlocked else "border: 1px solid #334155; background: rgba(30, 41, 59, 0.5); opacity: 0.65;"
            status_text = "<span style='color:#10B981; font-weight:600;'>✓ Unlocked</span>" if is_unlocked else "<span style='color:#94A3B8;'>🔒 Locked</span>"

            st.markdown(f"""
            <div style='{status_style} border-radius: 12px; padding: 16px; margin-bottom: 12px; min-height: 140px;'>
                <div style='font-size: 32px; margin-bottom: 4px;'>{badge['icon']}</div>
                <div style='font-size: 16px; font-weight: 700; color: #F8FAFC;'>{badge['name']}</div>
                <div style='font-size: 12px; color: #94A3B8; margin: 4px 0 8px 0;'>{badge['description']}</div>
                <div>{status_text}</div>
            </div>
            """, unsafe_allow_html=True)
