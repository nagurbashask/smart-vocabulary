"""
Smart Vocabulary Trainer with Spaced Repetition + AI Mnemonics
Main Streamlit Application with User Authentication (Login & Registration).
"""

import os
from datetime import date, datetime
import streamlit as st
import pandas as pd

# Core modules
import auth
import storage
import spaced_repetition as srs
from heap_manager import VocabHeapManager
import ai
import charts
import utils

# ---------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Smart Vocabulary Trainer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

utils.inject_custom_css()

# ---------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if "user" not in st.session_state:
    st.session_state["user"] = None

if "heap_manager" not in st.session_state:
    st.session_state["heap_manager"] = VocabHeapManager()

if "custom_api_key" not in st.session_state:
    st.session_state["custom_api_key"] = os.getenv("OPENAI_API_KEY", "")

if "review_index" not in st.session_state:
    st.session_state["review_index"] = 0

if "card_revealed" not in st.session_state:
    st.session_state["card_revealed"] = False

if "daily_quote" not in st.session_state:
    st.session_state["daily_quote"] = ai.generate_motivational_quote(st.session_state["custom_api_key"])

if "word_of_the_day" not in st.session_state:
    st.session_state["word_of_the_day"] = ai.generate_word_of_the_day(st.session_state["custom_api_key"])

if "quiz_session" not in st.session_state:
    st.session_state["quiz_session"] = {
        "active": False,
        "score": 0,
        "question_idx": 0,
        "questions": [],
        "answered": False,
        "selected_opt": None
    }


# =========================================================
# AUTHENTICATION SCREEN (LOGIN & REGISTER)
# =========================================================
if not st.session_state["authenticated"]:
    st.markdown('<div class="main-header" style="text-align:center; font-size:2.8rem; margin-top:20px;">🧠 Smart Vocabulary Trainer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text" style="text-align:center; font-size:1.15rem; margin-bottom:35px;">Master high-level vocabulary with AI mnemonics and adaptive Spaced Repetition (SM-2).</div>', unsafe_allow_html=True)

    auth_col_left, auth_col_right = st.columns([6, 5], gap="large")

    with auth_col_left:
        st.markdown("""
        <div style="background:linear-gradient(145deg, #1E293B 0%, #0F172A 100%); border:1px solid #334155; border-radius:20px; padding:28px; box-shadow: 0 10px 30px rgba(0,0,0,0.35);">
            <h3 style="color:#818CF8; font-weight:800; margin-bottom:16px;">✨ Accelerate Your Memory Retention</h3>
            
            <div style="margin-bottom:16px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">💡 AI-Generated Mnemonics</div>
                <div style="color:#94A3B8; font-size:0.9rem;">Turn abstract definitions into vivid visual and phonetic stories that stick instantly.</div>
            </div>

            <div style="margin-bottom:16px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">🧠 Min-Heap Spaced Repetition (SM-2)</div>
                <div style="color:#94A3B8; font-size:0.9rem;">Reviews are prioritized by Python's <code>heapq</code> queue so you practice at the precise moment of forgetting.</div>
            </div>

            <div style="margin-bottom:16px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">🎯 Interactive Quizzes & Achievements</div>
                <div style="color:#94A3B8; font-size:0.9rem;">Earn badges, maintain streaks, and test yourself with dynamically generated MCQs.</div>
            </div>

            <div style="margin-bottom:8px;">
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC;">📊 Visual Analytics & Growth Trajectory</div>
                <div style="color:#94A3B8; font-size:0.9rem;">Comprehensive Matplotlib charts track your learning pace, response distribution, and 7-day forecast.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with auth_col_right:
        auth_tab1, auth_tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])

        with auth_tab1:
            st.markdown("#### Welcome Back!")
            login_id = st.text_input("Username or Email", placeholder="e.g. demo_user or your email", key="login_id_input")
            login_pwd = st.text_input("Password", type="password", placeholder="••••••••", key="login_pwd_input")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚀 Sign In", type="primary", use_container_width=True):
                success, msg, user_data = auth.authenticate_user(login_id, login_pwd)
                if success:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user_data
                    storage.seed_user_defaults_if_empty(user_data["user_id"])
                    st.toast(f"Welcome back, {user_data['name']}!")
                    st.rerun()
                else:
                    st.error(msg)

            st.markdown("""
            <div style="text-align:center; margin:16px 0; color:#64748B; font-weight:600; font-size:0.85rem;">
                ── OR QUICK TEST ──
            </div>
            """, unsafe_allow_html=True)

            if st.button("⚡ Instant Demo Login (Alex Mercer)", use_container_width=True):
                success, msg, user_data = auth.authenticate_user("demo_user", "demo123")
                if success:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user_data
                    storage.seed_user_defaults_if_empty(user_data["user_id"])
                    st.rerun()

        with auth_tab2:
            st.markdown("#### Start Your Vocabulary Journey")
            reg_name = st.text_input("Full Name", placeholder="e.g. Jane Doe", key="reg_name_input")
            reg_username = st.text_input("Username *", placeholder="e.g. janedoe", key="reg_user_input")
            reg_email = st.text_input("Email Address *", placeholder="e.g. jane@example.com", key="reg_email_input")
            reg_pwd1 = st.text_input("Password *", type="password", placeholder="At least 4 characters", key="reg_pwd1_input")
            reg_pwd2 = st.text_input("Confirm Password *", type="password", placeholder="Repeat password", key="reg_pwd2_input")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("✨ Register & Start Learning", type="primary", use_container_width=True):
                if reg_pwd1 != reg_pwd2:
                    st.error("Passwords do not match. Please re-type your password.")
                else:
                    success, msg, user_data = auth.register_user(reg_username, reg_name, reg_email, reg_pwd1)
                    if success:
                        st.session_state["authenticated"] = True
                        st.session_state["user"] = user_data
                        storage.seed_user_defaults_if_empty(user_data["user_id"])
                        st.success("🎉 Account created successfully!")
                        st.rerun()
                    else:
                        st.error(msg)

    st.stop()


# =========================================================
# AUTHENTICATED APPLICATION
# =========================================================
current_user = st.session_state["user"]
current_user_id = current_user.get("user_id", "u-demo")
current_user_name = current_user.get("name", "User")
current_username = current_user.get("username", "user")

# Load scoped user data
vocab_df = storage.load_vocabulary(user_id=current_user_id)
history_df = storage.load_history(user_id=current_user_id)
heap_mgr: VocabHeapManager = st.session_state["heap_manager"]
heap_mgr.build_heap(vocab_df)

# Global metrics for current user
total_words = len(vocab_df)
due_words = heap_mgr.get_due_words(date.today())
due_count = len(due_words)
streak_days = utils.calculate_streak(history_df)
accuracy_pct = utils.calculate_overall_accuracy(history_df)
total_reviews = len(history_df)

mature_words_count = 0
if not vocab_df.empty and "interval" in vocab_df.columns:
    mature_words_count = (vocab_df["interval"].astype(int) > 21).sum()


# ---------------------------------------------------------
# Sidebar Navigation & User Profile
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:15px;">
        <span style="font-size: 2.2rem;">🧠</span>
        <div>
            <div style="font-size:1.25rem; font-weight:800; color:#F8FAFC; line-height:1.2;">SmartVocab</div>
            <div style="font-size:0.8rem; color:#818CF8; font-weight:600;">SRS + AI Mnemonics</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # User Profile Card
    st.markdown(f"""
    <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:10px 14px; margin-bottom:14px; display:flex; justify-content:space-between; align-items:center;">
        <div>
            <div style="font-weight:700; color:#F8FAFC; font-size:0.92rem;">👤 {current_user_name}</div>
            <div style="color:#94A3B8; font-size:0.78rem;">@{current_username}</div>
        </div>
        <span style="background:rgba(99,102,241,0.2); color:#818CF8; padding:2px 8px; border-radius:8px; font-size:0.75rem; font-weight:600;">Active</span>
    </div>
    """, unsafe_allow_html=True)

    # API Status Chip
    api_active = bool(ai.get_active_api_key(st.session_state.get("custom_api_key")))
    if api_active:
        st.markdown('<span style="background:rgba(16,185,129,0.2); color:#34D399; padding:3px 10px; border-radius:12px; font-size:0.8rem; font-weight:600;">🟢 OpenAI Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span style="background:rgba(245,158,11,0.2); color:#FBBF24; padding:3px 10px; border-radius:12px; font-size:0.8rem; font-weight:600;">🟡 Offline Heuristic Mode</span>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Navigation menu
    due_label = f" ({due_count})" if due_count > 0 else ""
    menu = st.radio(
        "Navigation",
        [
            "🏠 Home Dashboard",
            f"🧠 Today's Review{due_label}",
            "➕ Add Vocabulary",
            "🎯 AI Quiz Challenge",
            "🔍 Search & Manage",
            "📊 Analytics & Insights",
            "⚙️ Settings & API"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Quick Stats in Sidebar
    st.markdown(f"**🔥 Current Streak:** `{streak_days} Days`")
    st.markdown(f"**📚 Total Words:** `{total_words}`")
    st.markdown(f"**⏰ Due Today:** `{due_count}`")
    st.markdown(f"**🎯 Retention Score:** `{accuracy_pct}%`")

    st.markdown("---")
    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["user"] = None
        st.rerun()


# ---------------------------------------------------------
# 1. HOME DASHBOARD
# ---------------------------------------------------------
if menu == "🏠 Home Dashboard":
    st.markdown(f'<div class="main-header">Welcome, {current_user_name}! 👋</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Master English vocabulary with AI-powered mnemonics and an adaptive Spaced Repetition engine.</div>', unsafe_allow_html=True)

    # Motivational Quote Banner
    quote_data = st.session_state["daily_quote"]
    col_q1, col_q2 = st.columns([11, 1])
    with col_q1:
        st.markdown(f"""
        <div class="quote-banner">
            <span style="font-size:1.1rem; font-style:italic;">"{quote_data.get('quote', '')}"</span>
            <div style="font-size:0.85rem; color:#A5B4FC; margin-top:6px; font-weight:600;">— {quote_data.get('author', 'Unknown')}</div>
        </div>
        """, unsafe_allow_html=True)
    with col_q2:
        if st.button("🔄", help="Get new inspirational quote"):
            st.session_state["daily_quote"] = ai.generate_motivational_quote(st.session_state["custom_api_key"])
            st.rerun()

    # 5 Top Stat Metric Cards
    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Words</div>
            <div class="metric-value" style="color:#818CF8;">{total_words}</div>
            <div style="font-size:0.8rem; color:#94A3B8;">In Your Wordbook</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        due_color = "#EF4444" if due_count > 0 else "#10B981"
        st.markdown(f"""
        <div class="metric-card" style="border-color:{due_color};">
            <div class="metric-label">Due Today</div>
            <div class="metric-value" style="color:{due_color};">{due_count}</div>
            <div style="font-size:0.8rem; color:#94A3B8;">Ready for Review</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Streak</div>
            <div class="metric-value" style="color:#F59E0B;">🔥 {streak_days}</div>
            <div style="font-size:0.8rem; color:#94A3B8;">Consecutive Days</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Accuracy</div>
            <div class="metric-value" style="color:#10B981;">{accuracy_pct}%</div>
            <div style="font-size:0.8rem; color:#94A3B8;">Retention Score</div>
        </div>
        """, unsafe_allow_html=True)
    with m5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Reviews Done</div>
            <div class="metric-value" style="color:#38BDF8;">{total_reviews}</div>
            <div style="font-size:0.8rem; color:#94A3B8;">Completed Logs</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Word of the Day & Quick Review CTA
    left_col, right_col = st.columns([7, 5])

    with left_col:
        st.markdown("### 🌟 Word of the Day")
        wotd = st.session_state["word_of_the_day"]
        wotd_word = wotd.get("word", "")

        st.markdown(f"""
        <div class="flashcard-wrapper" style="padding:24px; border-color:#8B5CF6;">
            <div style="display:flex; align-items:center; justify-content:space-between;">
                <span class="flashcard-word" style="font-size:2rem;">{wotd_word}</span>
                <span class="flashcard-meta">{wotd.get('part_of_speech', 'Word')} • {wotd.get('difficulty', 'Medium')}</span>
            </div>
            <div style="font-size:1.15rem; color:#F8FAFC; margin:10px 0; font-weight:600;">{wotd.get('meaning', '')}</div>
            <div style="color:#94A3B8; font-size:0.95rem; margin-bottom:12px;">{wotd.get('explanation', '')}</div>
            <div class="flashcard-mnemonic">💡 <strong>Mnemonic:</strong> {wotd.get('mnemonic', '')}</div>
            <div class="flashcard-example">📝 "{wotd.get('example', '')}"</div>
        </div>
        """, unsafe_allow_html=True)

        already_in_vocab = not vocab_df.empty and (vocab_df["word"].str.lower() == wotd_word.lower()).any()
        c_btn1, c_btn2 = st.columns([3, 2])
        with c_btn1:
            if already_in_vocab:
                st.info("✅ This word is already in your vocabulary collection.")
            else:
                if st.button("➕ Add Word of the Day to My Wordbook", type="primary", use_container_width=True):
                    try:
                        storage.add_word_to_storage(wotd, user_id=current_user_id)
                        st.success(f"Added '{wotd_word}' to vocabulary!")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
        with c_btn2:
            if st.button("🎲 New Word of the Day", use_container_width=True):
                st.session_state["word_of_the_day"] = ai.generate_word_of_the_day(st.session_state["custom_api_key"])
                st.rerun()

    with right_col:
        st.markdown("### 🚀 Quick Actions")
        if due_count > 0:
            st.markdown(f"""
            <div style="background:linear-gradient(135deg, rgba(239,68,68,0.15) 0%, rgba(245,158,11,0.1) 100%); border:1px solid #EF4444; border-radius:14px; padding:18px; margin-bottom:16px;">
                <div style="font-size:1.1rem; font-weight:700; color:#FCA5A5;">⏰ {due_count} words due for review!</div>
                <div style="color:#E2E8F0; font-size:0.9rem; margin-top:4px;">Strengthen your neural connections before you forget.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:linear-gradient(135deg, rgba(16,185,129,0.15) 0%, rgba(6,182,212,0.1) 100%); border:1px solid #10B981; border-radius:14px; padding:18px; margin-bottom:16px;">
                <div style="font-size:1.1rem; font-weight:700; color:#6EE7B7;">🎉 You're all caught up today!</div>
                <div style="color:#E2E8F0; font-size:0.9rem; margin-top:4px;">Great work! Add new words or try an AI Quiz to boost your streak.</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("#### ⚡ Min-Heap Scheduling Root")
        earliest_word = heap_mgr.peek_earliest()
        if earliest_word:
            st.markdown(f"""
            <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:12px 16px; font-size:0.9rem;">
                <div><strong>Earliest Scheduled:</strong> <span style="color:#818CF8; font-weight:700;">{earliest_word.get('word')}</span></div>
                <div style="color:#94A3B8; font-size:0.82rem; margin-top:2px;">Due Date: <code>{earliest_word.get('next_review_date')}</code> | Interval: <code>{earliest_word.get('interval')}d</code></div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Achievement Badges
        st.markdown("### 🏆 Achievements & Badges")
        badges = utils.get_user_badges(total_words, total_reviews, streak_days, mature_words_count)
        badge_cols = st.columns(2)
        for i, b in enumerate(badges):
            col = badge_cols[i % 2]
            with col:
                opacity = "1.0" if b["unlocked"] else "0.55"
                status_icon = "✅" if b["unlocked"] else "🔒"
                st.markdown(f"""
                <div style="background:#1E293B; border:1px solid {'#F59E0B' if b['unlocked'] else '#334155'}; opacity:{opacity}; border-radius:10px; padding:10px; margin-bottom:8px;">
                    <div style="font-size:0.95rem; font-weight:700; color:{'#FBBF24' if b['unlocked'] else '#94A3B8'};">
                        {b['icon']} {b['name']} {status_icon}
                    </div>
                    <div style="font-size:0.78rem; color:#CBD5E1; margin-top:2px;">{b['description']}</div>
                    <div style="font-size:0.72rem; color:#818CF8; margin-top:4px;">{b['progress']}</div>
                </div>
                """, unsafe_allow_html=True)


# ---------------------------------------------------------
# 2. TODAY'S REVIEW (SRS ENGINE)
# ---------------------------------------------------------
elif "Today's Review" in menu:
    st.markdown('<div class="main-header">🧠 Today\'s Spaced Repetition Review</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Review due words scheduled by the Min-Heap priority queue. Rate your recall to optimize intervals.</div>', unsafe_allow_html=True)

    due_words = heap_mgr.get_due_words(date.today())
    total_due_count = len(due_words)

    if total_due_count == 0:
        st.balloons()
        st.markdown("""
        <div style="text-align:center; padding:48px 20px; background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:2px solid #10B981; border-radius:24px; margin:20px 0;">
            <div style="font-size:4rem; margin-bottom:12px;">🎉</div>
            <h2 style="color:#34D399; font-weight:800;">Congratulations! All Due Words Completed!</h2>
            <p style="color:#94A3B8; font-size:1.1rem; max-width:600px; margin:10px auto;">
                You have reviewed all scheduled vocabulary for today. Your memory traces have been consolidated!
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📅 Upcoming Reviews in the Next 7 Days")
        schedule = heap_mgr.get_upcoming_schedule(7, date.today())
        fig = charts.plot_upcoming_forecast(schedule)
        st.pyplot(fig)

    else:
        current_idx = min(st.session_state["review_index"], total_due_count - 1)
        if current_idx < 0:
            current_idx = 0
            st.session_state["review_index"] = 0

        current_word = due_words[current_idx]
        word_text = current_word.get("word", "")
        word_id = current_word.get("id", "")
        
        progress_val = (current_idx + 1) / total_due_count
        st.progress(progress_val, text=f"Reviewing word {current_idx + 1} of {total_due_count} ({round(progress_val*100)}%)")

        is_revealed = st.session_state["card_revealed"]

        st.markdown(f"""
        <div class="flashcard-wrapper">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="flashcard-word">{word_text}</span>
                <div>
                    <span class="flashcard-meta">{current_word.get('part_of_speech', 'Word')}</span>
                    <span class="flashcard-meta" style="border-color:#F59E0B; color:#FBBF24;">{current_word.get('difficulty', 'Medium')}</span>
                    <span class="flashcard-meta" style="border-color:#10B981; color:#34D399;">Interval: {current_word.get('interval', 1)}d</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if not is_revealed:
            st.markdown("""
            <div style="text-align:center; padding:30px 0; color:#94A3B8; font-style:italic;">
                🤔 Try to recall the meaning and mnemonic in your mind...
            </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("👀 Reveal Meaning & Mnemonic", type="primary", use_container_width=True):
                st.session_state["card_revealed"] = True
                st.rerun()

        else:
            st.markdown(f"""
            <div style="margin-top:16px;">
                <div style="font-size:1.3rem; font-weight:700; color:#F8FAFC; margin-bottom:6px;">
                    📖 {current_word.get('meaning', '')}
                </div>
                <div style="color:#CBD5E1; font-size:1rem; margin-bottom:14px;">
                    {current_word.get('explanation', '')}
                </div>
                <div class="flashcard-mnemonic">
                    💡 <strong>AI Mnemonic:</strong> {current_word.get('mnemonic', '')}
                </div>
                <div class="flashcard-example">
                    📝 <strong>Example:</strong> "{current_word.get('example', '')}"
                </div>
                <div style="font-size:0.85rem; color:#94A3B8; margin-top:10px;">
                    <strong>Synonyms:</strong> {current_word.get('synonyms', 'None')} | <strong>Antonyms:</strong> {current_word.get('antonyms', 'None')}
                </div>
            </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### How well did you recall this word?")
            btn_c1, btn_c2, btn_c3 = st.columns(3)

            old_interval = int(current_word.get("interval", 1))
            old_ease = float(current_word.get("ease_factor", 2.5))
            review_count = int(current_word.get("review_count", 0))

            with btn_c1:
                if st.button("🟢 Easy\n\n(Expand Interval)", use_container_width=True):
                    new_inv, new_ease, new_rc, next_date = srs.calculate_next_review(old_interval, old_ease, review_count, "easy")
                    storage.log_review(word_id, word_text, "easy", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"✅ '{word_text}' scheduled for {next_date} (+{new_inv} days)")
                    st.rerun()

            with btn_c2:
                if st.button("🟡 Medium\n\n(Moderate Interval)", use_container_width=True):
                    new_inv, new_ease, new_rc, next_date = srs.calculate_next_review(old_interval, old_ease, review_count, "medium")
                    storage.log_review(word_id, word_text, "medium", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"👍 '{word_text}' scheduled for {next_date} (+{new_inv} days)")
                    st.rerun()

            with btn_c3:
                if st.button("🔴 Hard\n\n(Reset to 1 Day)", use_container_width=True):
                    new_inv, new_ease, new_rc, next_date = srs.calculate_next_review(old_interval, old_ease, review_count, "hard")
                    storage.log_review(word_id, word_text, "hard", old_interval, new_inv, new_ease, user_id=current_user_id)
                    storage.update_word_in_storage(word_id, {
                        "interval": new_inv,
                        "ease_factor": new_ease,
                        "review_count": new_rc,
                        "last_reviewed": date.today().isoformat(),
                        "next_review_date": next_date
                    })
                    st.session_state["card_revealed"] = False
                    st.toast(f"🔄 '{word_text}' reset for tomorrow review (+1 day)")
                    st.rerun()


# ---------------------------------------------------------
# 3. ADD VOCABULARY
# ---------------------------------------------------------
elif menu == "➕ Add Vocabulary":
    st.markdown('<div class="main-header">➕ Add New Vocabulary</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Type a word, optionally provide your own definition, and let AI generate rich mnemonics, explanations, and examples.</div>', unsafe_allow_html=True)

    if "generated_word_data" not in st.session_state:
        st.session_state["generated_word_data"] = None

    c_input, c_preview = st.columns([5, 7])

    with c_input:
        st.markdown("### 1. Input Details")
        new_word = st.text_input("Vocabulary Word *", placeholder="e.g. Ephemeral, Quixotic, Gregarious...").strip()
        custom_meaning = st.text_input("Meaning (Optional clue/definition)", placeholder="Leave blank to let AI define automatically").strip()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✨ Generate with AI", type="primary", use_container_width=True, disabled=not bool(new_word)):
            with st.spinner(f"Generating AI mnemonics and linguistic data for '{new_word}'..."):
                gen_data = ai.generate_vocab_details(
                    word=new_word,
                    user_meaning=custom_meaning if custom_meaning else None,
                    api_key=st.session_state["custom_api_key"]
                )
                st.session_state["generated_word_data"] = gen_data
                st.success(f"Generated data for '{new_word}'!")

    with c_preview:
        st.markdown("### 2. Preview & Save")
        gen_data = st.session_state["generated_word_data"]

        if gen_data:
            with st.form("save_word_form"):
                st.markdown(f"**Word:** `{gen_data.get('word', '')}` *(Source: {gen_data.get('source', 'AI')})*")
                
                f_meaning = st.text_area("Dictionary Meaning", value=gen_data.get("meaning", ""), height=70)
                f_explanation = st.text_area("Simple Explanation", value=gen_data.get("explanation", ""), height=70)
                f_mnemonic = st.text_area("💡 AI-Generated Mnemonic", value=gen_data.get("mnemonic", ""), height=80)
                f_example = st.text_area("📝 Example Sentence", value=gen_data.get("example", ""), height=70)
                
                c_sub1, c_sub2, c_sub3 = st.columns(3)
                with c_sub1:
                    f_synonyms = st.text_input("Synonyms", value=gen_data.get("synonyms", ""))
                with c_sub2:
                    f_antonyms = st.text_input("Antonyms", value=gen_data.get("antonyms", ""))
                with c_sub3:
                    f_diff = st.selectbox(
                        "Difficulty",
                        ["Easy", "Medium", "Hard"],
                        index=["Easy", "Medium", "Hard"].index(gen_data.get("difficulty", "Medium")) if gen_data.get("difficulty") in ["Easy", "Medium", "Hard"] else 1
                    )

                f_pos = st.text_input("Part of Speech", value=gen_data.get("part_of_speech", "Noun/Adjective"))

                save_submitted = st.form_submit_button("💾 Save to Vocabulary & Schedule Review", type="primary", use_container_width=True)
                if save_submitted:
                    try:
                        word_record = {
                            "word": gen_data.get("word", "").strip().title(),
                            "meaning": f_meaning.strip(),
                            "explanation": f_explanation.strip(),
                            "mnemonic": f_mnemonic.strip(),
                            "example": f_example.strip(),
                            "synonyms": f_synonyms.strip(),
                            "antonyms": f_antonyms.strip(),
                            "difficulty": f_diff,
                            "part_of_speech": f_pos.strip(),
                            "review_count": 0,
                            "ease_factor": 2.5,
                            "interval": 0,
                            "next_review_date": date.today().isoformat()
                        }
                        saved_entry = storage.add_word_to_storage(word_record, user_id=current_user_id)
                        heap_mgr.push_word(saved_entry)
                        st.session_state["generated_word_data"] = None
                        st.success(f"🎉 '{word_record['word']}' successfully saved to vocabulary and added to today's review queue!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving word: {e}")
        else:
            st.info("👈 Enter a word on the left and click **✨ Generate with AI** to view and edit the generated mnemonic before saving.")


# ---------------------------------------------------------
# 4. AI QUIZ CHALLENGE
# ---------------------------------------------------------
elif menu == "🎯 AI Quiz Challenge":
    st.markdown('<div class="main-header">🎯 AI Vocabulary Quiz Challenge</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Test your vocabulary retention with multiple-choice questions dynamically generated from your wordbook.</div>', unsafe_allow_html=True)

    quiz_state = st.session_state["quiz_session"]
    all_words_list = vocab_df.to_dict("records") if not vocab_df.empty else []

    if len(all_words_list) < 4:
        st.warning("⚠️ You need at least 4 words in your vocabulary to generate a multiple-choice quiz. Add more words first!")
    else:
        if not quiz_state["active"]:
            st.markdown("""
            <div style="background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:1px solid #334155; border-radius:18px; padding:28px; text-align:center; max-width:650px; margin:20px auto;">
                <div style="font-size:3rem; margin-bottom:10px;">🏆</div>
                <h3 style="color:#F8FAFC;">Ready for a 5-Question Quiz?</h3>
                <p style="color:#94A3B8; font-size:0.95rem;">
                    Questions are crafted directly from your saved words and mnemonics to solidify retention.
                </p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🚀 Start Quiz Now", type="primary", use_container_width=True):
                import random
                selected_words = random.sample(all_words_list, min(5, len(all_words_list)))
                questions = [
                    ai.generate_quiz_question(w, all_words_list, st.session_state["custom_api_key"])
                    for w in selected_words
                ]
                st.session_state["quiz_session"] = {
                    "active": True,
                    "score": 0,
                    "question_idx": 0,
                    "questions": questions,
                    "answered": False,
                    "selected_opt": None
                }
                st.rerun()

        else:
            q_idx = quiz_state["question_idx"]
            questions = quiz_state["questions"]

            if q_idx >= len(questions):
                final_score = quiz_state["score"]
                total_q = len(questions)
                pct = round((final_score / total_q) * 100)

                st.balloons()
                st.markdown(f"""
                <div style="background:linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border:2px solid #8B5CF6; border-radius:20px; padding:32px; text-align:center; margin:20px auto; max-width:650px;">
                    <div style="font-size:3.5rem;">🎉</div>
                    <h2 style="color:#A78BFA; font-weight:800;">Quiz Completed!</h2>
                    <div style="font-size:2.4rem; font-weight:800; color:#F8FAFC; margin:12px 0;">{final_score} / {total_q} ({pct}%)</div>
                    <p style="color:#CBD5E1; font-size:1rem;">
                        {'Incredible mastery! Your vocabulary recall is razor-sharp.' if pct >= 80 else 'Good effort! Review the flashcards to master the words you missed.'}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                if st.button("🔄 Play Again", type="primary", use_container_width=True):
                    st.session_state["quiz_session"]["active"] = False
                    st.rerun()

            else:
                curr_q = questions[q_idx]
                st.progress((q_idx + 1) / len(questions), text=f"Question {q_idx + 1} of {len(questions)}")

                st.markdown(f"""
                <div style="background:#1E293B; border:1px solid #334155; border-radius:16px; padding:24px; margin:16px 0;">
                    <div style="font-size:1.3rem; font-weight:700; color:#F8FAFC;">
                        {curr_q['question']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if not quiz_state["answered"]:
                    for i, opt in enumerate(curr_q["options"]):
                        if st.button(f"**{chr(65+i)}.** {opt}", key=f"q_opt_{i}", use_container_width=True):
                            quiz_state["answered"] = True
                            quiz_state["selected_opt"] = i
                            if i == curr_q["correct_index"]:
                                quiz_state["score"] += 1
                            st.rerun()
                else:
                    user_sel = quiz_state["selected_opt"]
                    correct_sel = curr_q["correct_index"]

                    for i, opt in enumerate(curr_q["options"]):
                        if i == correct_sel:
                            st.markdown(f"""
                            <div style="background:rgba(16,185,129,0.2); border:1px solid #10B981; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#34D399; font-weight:600;">
                                ✅ <strong>{chr(65+i)}.</strong> {opt} (Correct)
                            </div>
                            """, unsafe_allow_html=True)
                        elif i == user_sel and user_sel != correct_sel:
                            st.markdown(f"""
                            <div style="background:rgba(239,68,68,0.2); border:1px solid #EF4444; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#F87171; font-weight:600;">
                                ❌ <strong>{chr(65+i)}.</strong> {opt} (Your Answer)
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div style="background:#1E293B; border:1px solid #334155; padding:12px 16px; border-radius:10px; margin-bottom:8px; color:#94A3B8;">
                                <strong>{chr(65+i)}.</strong> {opt}
                            </div>
                            """, unsafe_allow_html=True)

                    st.markdown(f"""
                    <div style="background:rgba(99,102,241,0.1); border-left:4px solid #6366F1; padding:14px; border-radius:0 10px 10px 0; margin:16px 0; color:#E2E8F0;">
                        {curr_q['explanation']}
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button("Next Question ➡️", type="primary", use_container_width=True):
                        quiz_state["question_idx"] += 1
                        quiz_state["answered"] = False
                        quiz_state["selected_opt"] = None
                        st.rerun()


# ---------------------------------------------------------
# 5. SEARCH & MANAGE VOCABULARY
# ---------------------------------------------------------
elif menu == "🔍 Search & Manage":
    st.markdown('<div class="main-header">🔍 Search & Manage Vocabulary</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Search words, view review histories, filter by difficulty or SRS stage, and export your personal wordbook.</div>', unsafe_allow_html=True)

    if vocab_df.empty:
        st.info("No vocabulary words saved yet. Add some words in the 'Add Vocabulary' tab!")
    else:
        col_s1, col_s2, col_s3 = st.columns([6, 3, 3])
        with col_s1:
            search_query = st.text_input("🔎 Search by word, meaning, mnemonic, or synonyms", placeholder="Type keyword...").strip().lower()
        with col_s2:
            diff_filter = st.selectbox("Difficulty Filter", ["All Difficulties", "Easy", "Medium", "Hard"])
        with col_s3:
            stage_filter = st.selectbox("SRS Stage", ["All Stages", "New", "Learning", "Young", "Mature"])

        filtered_df = vocab_df.copy()
        if search_query:
            filtered_df = filtered_df[
                filtered_df["word"].str.lower().str.contains(search_query) |
                filtered_df["meaning"].str.lower().str.contains(search_query) |
                filtered_df["mnemonic"].str.lower().str.contains(search_query) |
                filtered_df["synonyms"].str.lower().str.contains(search_query)
            ]
        if diff_filter != "All Difficulties":
            filtered_df = filtered_df[filtered_df["difficulty"] == diff_filter]
        if stage_filter != "All Stages":
            def check_stage(row):
                rc = int(row.get("review_count", 0))
                inv = int(row.get("interval", 0))
                return srs.get_srs_stage(inv, rc) == stage_filter
            filtered_df = filtered_df[filtered_df.apply(check_stage, axis=1)]

        st.caption(f"Showing {len(filtered_df)} of {len(vocab_df)} words")

        for _, row in filtered_df.iterrows():
            w_id = row.get("id", "")
            w_word = row.get("word", "")
            w_stage = srs.get_srs_stage(int(row.get("interval", 1)), int(row.get("review_count", 0)))
            w_stage_color = srs.get_stage_color(w_stage)

            with st.expander(f"**{w_word}** ({row.get('part_of_speech', 'Word')}) — `{row.get('difficulty', 'Medium')}` | Next: {row.get('next_review_date', 'N/A')}"):
                c_card1, c_card2 = st.columns([8, 4])
                with c_card1:
                    st.markdown(f"**Meaning:** {row.get('meaning', '')}")
                    if row.get('explanation'):
                        st.markdown(f"**Explanation:** {row.get('explanation', '')}")
                    st.markdown(f"💡 **Mnemonic:** `{row.get('mnemonic', '')}`")
                    st.markdown(f"📝 **Example:** *\"{row.get('example', '')}\"*")
                    st.markdown(f"**Synonyms:** {row.get('synonyms', 'None')} | **Antonyms:** {row.get('antonyms', 'None')}")

                with c_card2:
                    st.markdown(f"""
                    <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:12px; font-size:0.85rem;">
                        <div><strong>SRS Stage:</strong> <span style="color:{w_stage_color}; font-weight:700;">{w_stage}</span></div>
                        <div><strong>Interval:</strong> <code>{row.get('interval', 1)} days</code></div>
                        <div><strong>Ease Factor:</strong> <code>{row.get('ease_factor', 2.5)}</code></div>
                        <div><strong>Reviews Count:</strong> <code>{row.get('review_count', 0)}</code></div>
                        <div><strong>Next Review:</strong> <code>{row.get('next_review_date', '')}</code></div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️ Delete Word", key=f"del_{w_id}", use_container_width=True):
                        storage.delete_word_from_storage(w_id)
                        st.toast(f"Deleted '{w_word}'")
                        st.rerun()

        st.markdown("---")
        st.markdown("### 📥 Export Wordbook")
        e1, e2, e3 = st.columns(3)
        with e1:
            csv_data = vocab_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📄 Download as CSV",
                data=csv_data,
                file_name=f"smart_vocabulary_{date.today().isoformat()}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with e2:
            json_data = vocab_df.to_json(orient="records", indent=2).encode('utf-8')
            st.download_button(
                label="📦 Download as JSON",
                data=json_data,
                file_name=f"smart_vocabulary_{date.today().isoformat()}.json",
                mime="application/json",
                use_container_width=True
            )
        with e3:
            md_content = utils.export_vocabulary_markdown(vocab_df).encode('utf-8')
            st.download_button(
                label="📖 Download Markdown Book",
                data=md_content,
                file_name=f"smart_vocab_book_{date.today().isoformat()}.md",
                mime="text/markdown",
                use_container_width=True
            )


# ---------------------------------------------------------
# 6. ANALYTICS & INSIGHTS
# ---------------------------------------------------------
elif menu == "📊 Analytics & Insights":
    st.markdown('<div class="main-header">📊 Learning Analytics & Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Visualize your learning velocity, review consistency, response distribution, and future memory schedule with Matplotlib.</div>', unsafe_allow_html=True)

    row1_c1, row1_c2 = st.columns(2)
    with row1_c1:
        fig1 = charts.plot_learning_progress(vocab_df, history_df)
        st.pyplot(fig1)
    with row1_c2:
        fig2 = charts.plot_daily_reviews(history_df, days=7)
        st.pyplot(fig2)

    row2_c1, row2_c2 = st.columns(2)
    with row2_c1:
        fig3 = charts.plot_response_distribution(history_df)
        st.pyplot(fig3)
    with row2_c2:
        fig4 = charts.plot_srs_stages(vocab_df)
        st.pyplot(fig4)

    st.markdown("### 📅 Next 7-Day Review Workload Forecast")
    schedule = heap_mgr.get_upcoming_schedule(7, date.today())
    fig5 = charts.plot_upcoming_forecast(schedule)
    st.pyplot(fig5)


# ---------------------------------------------------------
# 7. SETTINGS & API
# ---------------------------------------------------------
elif menu == "⚙️ Settings & API":
    st.markdown('<div class="main-header">⚙️ Settings & API Configuration</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header-text">Configure OpenAI API keys, review algorithm parameters, or reset default demonstration datasets.</div>', unsafe_allow_html=True)

    c_set1, c_set2 = st.columns(2)

    with c_set1:
        st.markdown("### 🔑 OpenAI API Configuration")
        api_input = st.text_input(
            "OpenAI API Key",
            value=st.session_state.get("custom_api_key", ""),
            type="password",
            placeholder="sk-...",
            help="Stored securely in your active session. Leave empty to use built-in offline heuristic generator."
        )
        if st.button("💾 Save API Key", type="primary"):
            st.session_state["custom_api_key"] = api_input
            st.success("API key updated for current session!")
            st.rerun()

        st.markdown("""
        <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:16px; margin-top:16px; font-size:0.85rem; color:#94A3B8;">
            <strong>ℹ️ Offline Fallback Enabled:</strong> If no API key is provided, the app will automatically switch to offline heuristic mode, generating smart association mnemonics and sample dictionary entries seamlessly.
        </div>
        """, unsafe_allow_html=True)

    with c_set2:
        st.markdown("### 🗄️ Account & Data Reset")
        st.markdown("Reset your personal wordbook with 12 curated GRE/SAT vocabulary words, mnemonics, and review history.")
        
        if st.button("🔄 Reset My Words to Curated Sample Data"):
            storage.reset_user_data(current_user_id)
            st.session_state["heap_manager"].build_heap(storage.load_vocabulary(current_user_id))
            st.session_state["review_index"] = 0
            st.success("Reset your vocabulary and review history to curated sample data!")
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🧠 Spaced Repetition (SM-2) Multipliers")
        st.markdown("""
        - **Easy Response:** $Interval_{new} = Interval_{old} \\times EaseFactor \\times 1.3$, $EaseFactor + 0.15$
        - **Medium Response:** $Interval_{new} = Interval_{old} \\times EaseFactor$
        - **Hard Response:** $Interval_{new} = 1\\text{ day}$, $EaseFactor - 0.20$
        - **Queue Structure:** Python `heapq` Min-Heap ordered by `next_review_date` ($O(1)$ peek, $O(\\log N)$ insertion).
        """)
