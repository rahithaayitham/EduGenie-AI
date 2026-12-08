"""
Unit Tests for Gamification Rules and Badge Progression
"""

import pytest
import os
from config.config import BADGES, LEVEL_THRESHOLDS, XP_RULES
from database.database import create_user, get_gamification, award_xp, update_learning_streak
from authentication.password import generate_salt, hash_password

def test_gamification_initialization():
    salt = generate_salt()
    rand_email = f"badge_{os.urandom(4).hex()}@edugenie.ai"
    uid = create_user("Badge Student", rand_email, hash_password("p", salt), salt)
    assert uid is not None

    g = get_gamification(uid)
    assert g["total_xp"] == 0
    assert g["level"] == 1
    assert "first_step" in g["badges"]

def test_xp_award_and_badge_unlocks():
    salt = generate_salt()
    rand_email = f"hero_{os.urandom(4).hex()}@edugenie.ai"
    uid = create_user("Hero Student", rand_email, hash_password("p", salt), salt)
    assert uid is not None

    # Award 60 XP -> Should unlock "learner" badge
    aw1 = award_xp(uid, 60)
    assert aw1["total_xp"] == 60
    assert "learner" in aw1["badges"]

    # Award 100 more (Total 160) -> Should reach Level 2 and unlock "dedicated" badge
    aw2 = award_xp(uid, 100)
    assert aw2["total_xp"] == 160
    assert aw2["level"] >= 2
    assert "dedicated" in aw2["badges"]

    # Award 600 more (Total 760) -> Should unlock "scholar", "quiz_master", and "roadmap_champion"
    aw3 = award_xp(uid, 600)
    assert aw3["total_xp"] == 760
    assert aw3["level"] >= 4
    assert "scholar" in aw3["badges"]
    assert "quiz_master" in aw3["badges"]
    assert "roadmap_champion" in aw3["badges"]
