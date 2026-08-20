"""
Spaced Repetition System (SRS) Engine
Implements an enhanced SuperMemo-2 (SM-2) style algorithm for vocabulary scheduling.
"""

from datetime import date, datetime, timedelta
from typing import Dict, Any, Tuple


DEFAULT_EASE_FACTOR = 2.5
MIN_EASE_FACTOR = 1.3
MAX_EASE_FACTOR = 3.2


def calculate_next_review(
    current_interval: int,
    ease_factor: float,
    review_count: int,
    rating: str,
    base_date: date = None
) -> Tuple[int, float, int, str]:
    """
    Computes the updated interval, ease factor, review count, and next review date.

    Args:
        current_interval: Current interval in days.
        ease_factor: Current multiplier (default 2.5).
        review_count: Number of previous successful reviews.
        rating: One of 'easy', 'medium', 'hard'.
        base_date: The date to calculate from (defaults to today).

    Returns:
        Tuple of (new_interval: int, new_ease_factor: float, new_review_count: int, next_review_date_str: str)
    """
    if base_date is None:
        base_date = date.today()

    rating_normalized = rating.strip().lower()
    ease_factor = float(ease_factor) if ease_factor else DEFAULT_EASE_FACTOR
    current_interval = int(current_interval) if current_interval else 0
    review_count = int(review_count) if review_count else 0

    if rating_normalized == "easy":
        if review_count == 0:
            new_interval = 4
        elif review_count == 1:
            new_interval = max(6, round(current_interval * 2.0))
        else:
            new_interval = max(current_interval + 1, round(current_interval * ease_factor * 1.3))
        
        new_ease_factor = min(MAX_EASE_FACTOR, round(ease_factor + 0.15, 2))
        new_review_count = review_count + 1

    elif rating_normalized == "medium":
        if review_count == 0:
            new_interval = 2
        elif review_count == 1:
            new_interval = max(3, round(current_interval * 1.5))
        else:
            new_interval = max(current_interval + 1, round(current_interval * ease_factor))
        
        new_ease_factor = round(ease_factor, 2)
        new_review_count = review_count + 1

    elif rating_normalized == "hard":
        # Hard resets interval to 1 day for immediate reinforcement
        new_interval = 1
        new_ease_factor = max(MIN_EASE_FACTOR, round(ease_factor - 0.20, 2))
        # Keep review count or slight penalty
        new_review_count = max(0, review_count)

    else:
        # Fallback default
        new_interval = 1
        new_ease_factor = ease_factor
        new_review_count = review_count

    next_review = base_date + timedelta(days=new_interval)
    next_review_str = next_review.isoformat()

    return new_interval, new_ease_factor, new_review_count, next_review_str


def get_srs_stage(interval: int, review_count: int) -> str:
    """
    Returns the SRS mastery bucket for a given word.
    """
    if review_count == 0:
        return "New"
    elif interval <= 3:
        return "Learning"
    elif interval <= 21:
        return "Young"
    else:
        return "Mature"


def get_stage_color(stage: str) -> str:
    """
    Returns a consistent hex badge color for each SRS stage.
    """
    colors = {
        "New": "#6366F1",      # Indigo
        "Learning": "#F59E0B", # Amber
        "Young": "#3B82F6",    # Blue
        "Mature": "#10B981"    # Emerald Green
    }
    return colors.get(stage, "#6B7280")
