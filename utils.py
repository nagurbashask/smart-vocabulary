"""
Utility Functions: Styling, Streak & Badge Gamification, and Data Export.
"""

from datetime import date, datetime, timedelta
from typing import Dict, Any, List
import pandas as pd
import streamlit as st


def inject_custom_css():
    """
    Injects custom CSS styling for a modern, sleek, portfolio-ready appearance.
    """
    st.markdown("""
    <style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Gradient Header Accent */
    .main-header {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #EC4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.3rem;
        letter-spacing: -0.02em;
        margin-bottom: 0.2rem;
    }

    .sub-header-text {
        color: #94A3B8;
        font-size: 1.05rem;
        font-weight: 400;
        margin-bottom: 1.5rem;
    }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(145deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.4);
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #6366F1;
    }

    .metric-value {
        font-size: 2.1rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 4px 0;
    }

    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
    }

    /* Modern Flashcard Container */
    .flashcard-wrapper {
        background: linear-gradient(160deg, #1E293B 0%, #0F172A 100%);
        border: 2px solid #3B82F6;
        border-radius: 20px;
        padding: 32px;
        box-shadow: 0 10px 30px -5px rgba(59, 130, 246, 0.2);
        margin: 20px 0;
    }

    .flashcard-word {
        font-size: 2.6rem;
        font-weight: 800;
        color: #F8FAFC;
        letter-spacing: -0.01em;
        margin-bottom: 4px;
    }

    .flashcard-meta {
        display: inline-block;
        background: rgba(99, 102, 241, 0.15);
        color: #818CF8;
        border: 1px solid rgba(99, 102, 241, 0.3);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 16px;
    }

    .flashcard-mnemonic {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(234, 88, 12, 0.05) 100%);
        border-left: 4px solid #F59E0B;
        padding: 14px 18px;
        border-radius: 0 12px 12px 0;
        margin: 16px 0;
        color: #FDE68A;
        font-size: 1.05rem;
    }

    .flashcard-example {
        background: rgba(15, 23, 42, 0.6);
        border-left: 4px solid #10B981;
        padding: 12px 16px;
        border-radius: 0 10px 10px 0;
        margin: 12px 0;
        color: #E2E8F0;
        font-style: italic;
    }

    /* Badges */
    .badge-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #1E293B;
        border: 1px solid #475569;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        color: #F1F5F9;
        margin: 4px;
    }
    .badge-unlocked {
        border-color: #F59E0B;
        background: rgba(245, 158, 11, 0.15);
        color: #FBBF24;
    }

    /* Motivational Banner */
    .quote-banner {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.12) 0%, rgba(139, 92, 246, 0.08) 100%);
        border: 1px dashed #6366F1;
        border-radius: 14px;
        padding: 14px 20px;
        margin-bottom: 20px;
        color: #E2E8F0;
    }

    /* Button Stylings */
    .stButton button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    </style>
    """, unsafe_allow_html=True)


def calculate_streak(history_df: pd.DataFrame) -> int:
    """
    Calculates consecutive learning days based on review history timestamps.
    """
    if history_df.empty or "timestamp" not in history_df.columns:
        return 0

    try:
        review_dates = sorted(
            list(set(pd.to_datetime(history_df["timestamp"].dropna()).dt.date)),
            reverse=True
        )
        if not review_dates:
            return 0

        today = date.today()
        streak = 0
        current_check = today

        # If user hasn't reviewed today yet, check starting from yesterday
        if review_dates[0] < today:
            if review_dates[0] == today - timedelta(days=1):
                current_check = today - timedelta(days=1)
            else:
                return 0

        for r_date in review_dates:
            if r_date == current_check:
                streak += 1
                current_check = current_check - timedelta(days=1)
            elif r_date < current_check:
                break

        return streak
    except Exception:
        return 1


def calculate_overall_accuracy(history_df: pd.DataFrame) -> float:
    """
    Computes overall retention/accuracy score (0-100%).
    """
    if history_df.empty or "rating" not in history_df.columns:
        return 0.0

    ratings = history_df["rating"].str.lower()
    easy_count = (ratings == "easy").sum()
    medium_count = (ratings == "medium").sum()
    total = len(ratings)

    if total == 0:
        return 0.0

    score = ((easy_count * 1.0 + medium_count * 0.7) / total) * 100
    return round(score, 1)


def get_user_badges(vocab_count: int, review_count: int, streak_days: int, mature_count: int) -> List[Dict[str, Any]]:
    """
    Computes list of achievement badges and their unlocked status.
    """
    badges = [
        {
            "id": "b1",
            "name": "Word Novice",
            "icon": "🌱",
            "description": "Add at least 5 vocabulary words",
            "unlocked": vocab_count >= 5,
            "progress": f"{min(vocab_count, 5)}/5 words"
        },
        {
            "id": "b2",
            "name": "Vocab Scholar",
            "icon": "📚",
            "description": "Add at least 15 vocabulary words",
            "unlocked": vocab_count >= 15,
            "progress": f"{min(vocab_count, 15)}/15 words"
        },
        {
            "id": "b3",
            "name": "Review Starter",
            "icon": "⚡",
            "description": "Complete 5 spaced repetition reviews",
            "unlocked": review_count >= 5,
            "progress": f"{min(review_count, 5)}/5 reviews"
        },
        {
            "id": "b4",
            "name": "Review Marathoner",
            "icon": "🏃",
            "description": "Complete 20 spaced repetition reviews",
            "unlocked": review_count >= 20,
            "progress": f"{min(review_count, 20)}/20 reviews"
        },
        {
            "id": "b5",
            "name": "Streak Flame",
            "icon": "🔥",
            "description": "Maintain a 3-day continuous review streak",
            "unlocked": streak_days >= 3,
            "progress": f"{min(streak_days, 3)}/3 days"
        },
        {
            "id": "b6",
            "name": "Memory Titan",
            "icon": "🧠",
            "description": "Advance 3 words into the Mature SRS stage",
            "unlocked": mature_count >= 3,
            "progress": f"{min(mature_count, 3)}/3 mature words"
        },
    ]
    return badges


def export_vocabulary_markdown(df: pd.DataFrame) -> str:
    """
    Converts vocabulary dataframe to clean, printable Markdown.
    """
    if df.empty:
        return "# Smart Vocabulary Trainer\n\nNo words in vocabulary yet."

    md = ["# 📖 Smart Vocabulary Trainer - Wordbook\n"]
    md.append(f"*Generated on {date.today().strftime('%B %d, %Y')} | Total Words: {len(df)}*\n\n---\n")

    for _, row in df.iterrows():
        md.append(f"## **{row.get('word', '')}** *({row.get('part_of_speech', 'Word')})* — `{row.get('difficulty', 'Medium')}`")
        md.append(f"- **Meaning:** {row.get('meaning', '')}")
        if row.get('explanation'):
            md.append(f"- **Explanation:** {row.get('explanation', '')}")
        if row.get('mnemonic'):
            md.append(f"- 💡 **Mnemonic:** {row.get('mnemonic', '')}")
        if row.get('example'):
            md.append(f"- 📝 **Example:** *\"{row.get('example', '')}\"*")
        if row.get('synonyms'):
            md.append(f"- **Synonyms:** {row.get('synonyms', '')}")
        md.append(f"- **SRS Interval:** {row.get('interval', 1)} days | **Next Review:** {row.get('next_review_date', 'N/A')}\n")

    return "\n".join(md)
