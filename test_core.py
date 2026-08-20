"""
Unit Verification Script for Smart Vocabulary Trainer Core Modules.
"""

from datetime import date, timedelta
import pandas as pd
import storage
import spaced_repetition as srs
from heap_manager import VocabHeapManager
import ai
import charts
import utils


def test_srs():
    print("Testing Spaced Repetition Logic...")
    # Easy test
    inv, ease, count, n_date = srs.calculate_next_review(0, 2.5, 0, "easy")
    assert inv == 4, f"Expected 4 days for first easy review, got {inv}"
    assert count == 1, f"Expected count 1, got {count}"
    assert ease > 2.5, f"Expected ease > 2.5, got {ease}"

    # Hard test (reset to 1)
    inv_h, ease_h, count_h, n_date_h = srs.calculate_next_review(10, 2.8, 5, "hard")
    assert inv_h == 1, f"Expected interval reset to 1 on hard, got {inv_h}"
    assert ease_h < 2.8, f"Expected ease reduction on hard, got {ease_h}"
    print("[PASS] SRS logic passed!")


def test_heap():
    print("Testing Min-Heap Queue...")
    heap_mgr = VocabHeapManager()
    today = date.today()

    sample_df = pd.DataFrame([
        {"id": "1", "word": "WordA", "next_review_date": (today + timedelta(days=2)).isoformat(), "interval": 2, "ease_factor": 2.5},
        {"id": "2", "word": "WordB", "next_review_date": today.isoformat(), "interval": 1, "ease_factor": 2.5},
        {"id": "3", "word": "WordC", "next_review_date": (today - timedelta(days=1)).isoformat(), "interval": 1, "ease_factor": 2.5},
    ])
    heap_mgr.build_heap(sample_df)

    due = heap_mgr.get_due_words(today)
    assert len(due) == 2, f"Expected 2 due words (today and past), got {len(due)}"
    assert due[0]["word"] == "WordC", f"Expected WordC (past date) to be highest priority, got {due[0]['word']}"
    assert due[1]["word"] == "WordB", f"Expected WordB to be second priority, got {due[1]['word']}"
    print("[PASS] Min-Heap priority scheduling passed!")


def test_storage():
    print("Testing Storage Seeding...")
    vocab_df = storage.load_vocabulary()
    assert len(vocab_df) >= 10, f"Expected at least 10 seeded words, got {len(vocab_df)}"
    hist_df = storage.load_history()
    assert len(hist_df) >= 3, f"Expected at least 3 seeded review logs, got {len(hist_df)}"
    print("[PASS] Storage seeding and schema verified!")


def test_ai_fallback():
    print("Testing AI heuristic fallback...")
    res = ai.generate_vocab_details("Perspicacious")
    assert "meaning" in res and "mnemonic" in res
    assert res["word"] == "Perspicacious"
    print("[PASS] AI heuristic fallback passed!")


def test_charts():
    print("Testing Charts Generation...")
    vocab_df = storage.load_vocabulary()
    hist_df = storage.load_history()
    fig1 = charts.plot_learning_progress(vocab_df, hist_df)
    fig2 = charts.plot_daily_reviews(hist_df)
    fig3 = charts.plot_response_distribution(hist_df)
    fig4 = charts.plot_srs_stages(vocab_df)
    assert fig1 is not None and fig2 is not None and fig3 is not None and fig4 is not None
    print("[PASS] Chart plotting passed!")


def test_auth():
    print("Testing User Authentication...")
    import auth
    import uuid
    auth.ensure_users_file()
    # Test Demo Login
    ok, msg, u = auth.authenticate_user("demo_user", "demo123")
    assert ok, f"Demo login failed: {msg}"
    assert u["username"] == "demo_user"

    # Test Registration with random unique username
    test_user = f"user_{uuid.uuid4().hex[:8]}"
    ok_reg, msg_reg, u_reg = auth.register_user(test_user, "Test User", f"{test_user}@test.com", "pass123")
    assert ok_reg, f"Registration failed: {msg_reg}"

    # Test Duplicate Registration Prevention
    ok_dup, msg_dup, _ = auth.register_user(test_user, "Test User", f"{test_user}@test.com", "pass123")
    assert not ok_dup, "Duplicate registration should fail"
    print("[PASS] User Authentication & Registration passed!")


if __name__ == "__main__":
    test_srs()
    test_heap()
    test_storage()
    test_ai_fallback()
    test_charts()
    test_auth()
    print("\nALL CORE MODULE VERIFICATIONS PASSED SUCCESSFULLY!")
