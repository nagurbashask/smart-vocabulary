"""
Data Storage & Persistence Layer.
Manages vocabulary.csv and review_history.csv with multi-user isolation, Pandas persistence, and auto-seeding.
"""

import os
import uuid
from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional
import pandas as pd


VOCAB_FILE = "vocabulary.csv"
HISTORY_FILE = "review_history.csv"

VOCAB_COLUMNS = [
    "id",
    "user_id",
    "word",
    "meaning",
    "explanation",
    "mnemonic",
    "example",
    "synonyms",
    "antonyms",
    "difficulty",
    "part_of_speech",
    "review_count",
    "ease_factor",
    "interval",
    "last_reviewed",
    "next_review_date",
    "created_at",
]

HISTORY_COLUMNS = [
    "history_id",
    "user_id",
    "word_id",
    "word",
    "rating",
    "interval_before",
    "interval_after",
    "ease_factor_after",
    "timestamp",
]


def get_default_vocabulary_seed(user_id: str = "u-demo") -> List[Dict[str, Any]]:
    """
    Returns a rich initial dataset of 12 curated words with mnemonics,
    designed to showcase the SRS scheduling immediately for the given user.
    """
    today = date.today()
    yesterday = today - timedelta(days=1)
    two_days_ago = today - timedelta(days=2)
    tomorrow = today + timedelta(days=1)
    in_three_days = today + timedelta(days=3)
    in_five_days = today + timedelta(days=5)

    words = [
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Ephemeral",
            "meaning": "Lasting for a very short time; fleeting.",
            "explanation": "Something that appears and disappears quickly, like a shooting star or morning dew.",
            "mnemonic": "Think 'E-Ph-one' battery life — it lasts for a very short, fleeting time!",
            "example": "The beauty of a sunset is ephemeral, lasting only a few breathtaking minutes.",
            "synonyms": "transient, fleeting, evanescent, short-lived",
            "antonyms": "permanent, everlasting, perpetual",
            "difficulty": "Medium",
            "part_of_speech": "Adjective",
            "review_count": 1,
            "ease_factor": 2.5,
            "interval": 1,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": today.isoformat(),  # Due today!
            "created_at": (today - timedelta(days=5)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Ubiquitous",
            "meaning": "Present, appearing, or found everywhere.",
            "explanation": "Existing in all places at once, like smartphones or air.",
            "mnemonic": "Think 'You big with us' — smartphones are so big with us they are EVERYWHERE.",
            "example": "Smartphones have become ubiquitous in modern urban societies.",
            "synonyms": "omnipresent, pervasive, universal",
            "antonyms": "rare, scarce, isolated",
            "difficulty": "Medium",
            "part_of_speech": "Adjective",
            "review_count": 2,
            "ease_factor": 2.65,
            "interval": 2,
            "last_reviewed": two_days_ago.isoformat(),
            "next_review_date": today.isoformat(),  # Due today!
            "created_at": (today - timedelta(days=6)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Serendipity",
            "meaning": "The occurrence of events by chance in a happy or beneficial way.",
            "explanation": "Finding something wonderful without actively looking for it.",
            "mnemonic": "Think 'Serene + Dip' — you take a calm dip in the pool and find a gold coin!",
            "example": "Finding my dream job while browsing a travel blog was pure serendipity.",
            "synonyms": "fluke, happy chance, good fortune, providence",
            "antonyms": "bad luck, misfortune, deliberate design",
            "difficulty": "Easy",
            "part_of_speech": "Noun",
            "review_count": 0,
            "ease_factor": 2.5,
            "interval": 0,
            "last_reviewed": "",
            "next_review_date": today.isoformat(),  # Due today (new word)!
            "created_at": today.isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Mellifluous",
            "meaning": "Sweet or musical; pleasant to hear.",
            "explanation": "A smooth, honey-like sound that soothes your ears.",
            "mnemonic": "Think 'Mel + Flow' — a melody that flows like sweet honey.",
            "example": "The singer captivated the audience with her mellifluous voice.",
            "synonyms": "dulcet, euphonious, lyrical, sweet-sounding",
            "antonyms": "cacophonous, grating, harsh, discordant",
            "difficulty": "Hard",
            "part_of_speech": "Adjective",
            "review_count": 3,
            "ease_factor": 2.7,
            "interval": 4,
            "last_reviewed": (today - timedelta(days=4)).isoformat(),
            "next_review_date": today.isoformat(),  # Due today!
            "created_at": (today - timedelta(days=10)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Pernicious",
            "meaning": "Having a harmful effect, especially in a gradual or subtle way.",
            "explanation": "Damaging quietly from the inside over time, like toxic habits.",
            "mnemonic": "Think 'Pernicious looks like Poisonous' — toxic effects creeping up subtly.",
            "example": "The pernicious influence of constant doom-scrolling affected his mental health.",
            "synonyms": "harmful, destructive, injurious, deleterious",
            "antonyms": "beneficial, harmless, salutary",
            "difficulty": "Hard",
            "part_of_speech": "Adjective",
            "review_count": 1,
            "ease_factor": 2.3,
            "interval": 1,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": today.isoformat(),  # Due today!
            "created_at": (today - timedelta(days=3)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Loquacious",
            "meaning": "Tending to talk a great deal; talkative.",
            "explanation": "Someone who loves to chat continuously.",
            "mnemonic": "Think 'Loq' (talk, like dialogue/elocution) — full of endless talking!",
            "example": "The loquacious host kept the party lively with endless entertaining stories.",
            "synonyms": "garrulous, talkative, voluble, chatty",
            "antonyms": "taciturn, reserved, reticent, quiet",
            "difficulty": "Medium",
            "part_of_speech": "Adjective",
            "review_count": 2,
            "ease_factor": 2.5,
            "interval": 3,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": (today + timedelta(days=2)).isoformat(),
            "created_at": (today - timedelta(days=7)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Cacophony",
            "meaning": "A harsh, discordant mixture of sounds.",
            "explanation": "An unpleasant loud noise where nothing harmonizes, like heavy traffic horns.",
            "mnemonic": "Think 'Cough + Phone' — coughing into a broken phone speaker sounds awful!",
            "example": "A cacophony of car horns and construction drills echoed through the alley.",
            "synonyms": "din, racket, clamor, dissonance",
            "antonyms": "harmony, euphony, symphony, silence",
            "difficulty": "Easy",
            "part_of_speech": "Noun",
            "review_count": 3,
            "ease_factor": 2.65,
            "interval": 5,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": (today + timedelta(days=4)).isoformat(),
            "created_at": (today - timedelta(days=8)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Enervate",
            "meaning": "To cause someone to feel drained of energy or vitality; weaken.",
            "explanation": "To sap someone's physical or mental strength completely.",
            "mnemonic": "Think 'Energy + Evaporate' — your energy evaporated into thin air!",
            "example": "The scorching desert heat threatened to enervate the exhausted hikers.",
            "synonyms": "exhaust, fatigue, debilitate, sap",
            "antonyms": "energize, invigorate, strengthen",
            "difficulty": "Hard",
            "part_of_speech": "Verb",
            "review_count": 1,
            "ease_factor": 2.5,
            "interval": 2,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": tomorrow.isoformat(),
            "created_at": (today - timedelta(days=4)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Sanguine",
            "meaning": "Optimistic or positive, especially in an apparently bad or difficult situation.",
            "explanation": "Being cheerful, hopeful, and confident even during tough times.",
            "mnemonic": "Think 'Penguin in the Sun' — cheerfully chilling under the warm sun!",
            "example": "Despite the unexpected market downturn, she remained sanguine about her startup.",
            "synonyms": "optimistic, confident, buoyant, hopeful",
            "antonyms": "pessimistic, gloomy, despondent",
            "difficulty": "Medium",
            "part_of_speech": "Adjective",
            "review_count": 2,
            "ease_factor": 2.6,
            "interval": 4,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": in_three_days.isoformat(),
            "created_at": (today - timedelta(days=6)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Fastidious",
            "meaning": "Very attentive to and concerned about accuracy and detail; meticulous.",
            "explanation": "Extremely neat, fussy, and demanding perfection in every tiny detail.",
            "mnemonic": "Think 'Fast + Tidy' — tidying up super fast and perfectly without a single speck!",
            "example": "The editor was fastidious about grammar, catching every misplaced comma.",
            "synonyms": "meticulous, scrupulous, punctilious, painstaking",
            "antonyms": "careless, sloppy, lax",
            "difficulty": "Medium",
            "part_of_speech": "Adjective",
            "review_count": 4,
            "ease_factor": 2.8,
            "interval": 7,
            "last_reviewed": (today - timedelta(days=2)).isoformat(),
            "next_review_date": in_five_days.isoformat(),
            "created_at": (today - timedelta(days=12)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Pragmatic",
            "meaning": "Dealing with things sensibly and realistically based on practical rather than theoretical considerations.",
            "explanation": "Focused on what actually works in the real world rather than abstract ideals.",
            "mnemonic": "Think 'Practical Magic' — solving problems with practical and realistic action.",
            "example": "Instead of waiting for ideal conditions, they took a pragmatic approach to launch.",
            "synonyms": "practical, sensible, matter-of-fact, realistic",
            "antonyms": "idealistic, impractical, visionary",
            "difficulty": "Easy",
            "part_of_speech": "Adjective",
            "review_count": 3,
            "ease_factor": 2.7,
            "interval": 6,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": (today + timedelta(days=5)).isoformat(),
            "created_at": (today - timedelta(days=9)).isoformat(),
        },
        {
            "id": f"v-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Surreptitious",
            "meaning": "Kept secret, especially because it would not be approved of.",
            "explanation": "Done by stealth or secretively, like sneaking a snack at midnight.",
            "mnemonic": "Think 'Syrup Dishes' — stealthily licking the sweet syrup dishes when no one is looking!",
            "example": "He cast a surreptitious glance at his watch during the lengthy meeting.",
            "synonyms": "clandestine, covert, secretive, stealthy",
            "antonyms": "open, blatant, overt, public",
            "difficulty": "Hard",
            "part_of_speech": "Adjective",
            "review_count": 1,
            "ease_factor": 2.4,
            "interval": 2,
            "last_reviewed": yesterday.isoformat(),
            "next_review_date": tomorrow.isoformat(),
            "created_at": (today - timedelta(days=4)).isoformat(),
        },
    ]
    return words


def get_default_history_seed(user_id: str = "u-demo") -> List[Dict[str, Any]]:
    """
    Returns initial review logs corresponding to the seeded words.
    """
    today = date.today()
    logs = [
        {
            "history_id": f"h-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word_id": "v-001",
            "word": "Ephemeral",
            "rating": "medium",
            "interval_before": 0,
            "interval_after": 1,
            "ease_factor_after": 2.5,
            "timestamp": (datetime.now() - timedelta(days=1)).isoformat(timespec="seconds"),
        },
        {
            "history_id": f"h-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Ubiquitous",
            "rating": "easy",
            "interval_before": 1,
            "interval_after": 2,
            "ease_factor_after": 2.65,
            "timestamp": (datetime.now() - timedelta(days=2)).isoformat(timespec="seconds"),
        },
        {
            "history_id": f"h-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Mellifluous",
            "rating": "easy",
            "interval_before": 2,
            "interval_after": 4,
            "ease_factor_after": 2.7,
            "timestamp": (datetime.now() - timedelta(days=4)).isoformat(timespec="seconds"),
        },
        {
            "history_id": f"h-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Pernicious",
            "rating": "hard",
            "interval_before": 2,
            "interval_after": 1,
            "ease_factor_after": 2.3,
            "timestamp": (datetime.now() - timedelta(days=1)).isoformat(timespec="seconds"),
        },
        {
            "history_id": f"h-{uuid.uuid4().hex[:6]}",
            "user_id": user_id,
            "word": "Fastidious",
            "rating": "easy",
            "interval_before": 4,
            "interval_after": 7,
            "ease_factor_after": 2.8,
            "timestamp": (datetime.now() - timedelta(days=2)).isoformat(timespec="seconds"),
        },
    ]
    return logs


def ensure_data_files() -> None:
    """
    Ensures vocabulary.csv and review_history.csv exist and are populated.
    """
    if not os.path.exists(VOCAB_FILE) or os.path.getsize(VOCAB_FILE) == 0:
        seed_vocab = get_default_vocabulary_seed("u-demo")
        df = pd.DataFrame(seed_vocab)
        df.to_csv(VOCAB_FILE, index=False)
    else:
        try:
            df = pd.read_csv(VOCAB_FILE, dtype=str)
            if "user_id" not in df.columns:
                df["user_id"] = "u-demo"
                df.to_csv(VOCAB_FILE, index=False)
        except Exception:
            pass

    if not os.path.exists(HISTORY_FILE) or os.path.getsize(HISTORY_FILE) == 0:
        seed_history = get_default_history_seed("u-demo")
        df = pd.DataFrame(seed_history)
        df.to_csv(HISTORY_FILE, index=False)
    else:
        try:
            df = pd.read_csv(HISTORY_FILE, dtype=str)
            if "user_id" not in df.columns:
                df["user_id"] = "u-demo"
                df.to_csv(HISTORY_FILE, index=False)
        except Exception:
            pass


def seed_user_defaults_if_empty(user_id: str) -> None:
    """
    Seeds initial vocabulary words for a newly registered user if they have none.
    """
    ensure_data_files()
    df = load_vocabulary(user_id=None)
    user_words = df[df["user_id"] == str(user_id)] if not df.empty and "user_id" in df.columns else pd.DataFrame()
    
    if user_words.empty:
        new_words = get_default_vocabulary_seed(str(user_id))
        new_logs = get_default_history_seed(str(user_id))
        
        updated_vocab = pd.concat([df, pd.DataFrame(new_words)], ignore_index=True)
        save_all_vocabulary(updated_vocab)
        
        hist_df = load_history(user_id=None)
        updated_hist = pd.concat([hist_df, pd.DataFrame(new_logs)], ignore_index=True)
        updated_hist.to_csv(HISTORY_FILE, index=False)


def load_vocabulary(user_id: Optional[str] = None) -> pd.DataFrame:
    """
    Loads the vocabulary dataframe, filtering by user_id if provided.
    """
    ensure_data_files()
    try:
        df = pd.read_csv(VOCAB_FILE, dtype=str)
        for col in VOCAB_COLUMNS:
            if col not in df.columns:
                df[col] = "u-demo" if col == "user_id" else ""
        
        df["interval"] = pd.to_numeric(df["interval"], errors="coerce").fillna(1).astype(int)
        df["ease_factor"] = pd.to_numeric(df["ease_factor"], errors="coerce").fillna(2.5).astype(float)
        df["review_count"] = pd.to_numeric(df["review_count"], errors="coerce").fillna(0).astype(int)
        df["word"] = df["word"].fillna("").astype(str)
        df["meaning"] = df["meaning"].fillna("").astype(str)
        df["mnemonic"] = df["mnemonic"].fillna("").astype(str)
        df["difficulty"] = df["difficulty"].fillna("Medium").astype(str)

        if user_id:
            return df[df["user_id"] == str(user_id)].reset_index(drop=True)
        return df
    except Exception:
        seed_vocab = get_default_vocabulary_seed(user_id or "u-demo")
        df = pd.DataFrame(seed_vocab)
        df.to_csv(VOCAB_FILE, index=False)
        return df


def save_all_vocabulary(df: pd.DataFrame) -> None:
    """
    Saves complete vocabulary dataframe to CSV atomically.
    """
    temp_file = f"{VOCAB_FILE}.tmp"
    df.to_csv(temp_file, index=False)
    if os.path.exists(temp_file):
        if os.path.exists(VOCAB_FILE):
            os.remove(VOCAB_FILE)
        os.rename(temp_file, VOCAB_FILE)


def load_history(user_id: Optional[str] = None) -> pd.DataFrame:
    """
    Loads review history logs dataframe, filtering by user_id if provided.
    """
    ensure_data_files()
    try:
        df = pd.read_csv(HISTORY_FILE)
        for col in HISTORY_COLUMNS:
            if col not in df.columns:
                df[col] = "u-demo" if col == "user_id" else ""
        if user_id:
            return df[df["user_id"] == str(user_id)].reset_index(drop=True)
        return df
    except Exception:
        seed_history = get_default_history_seed(user_id or "u-demo")
        df = pd.DataFrame(seed_history)
        df.to_csv(HISTORY_FILE, index=False)
        return df


def log_review(
    word_id: str,
    word: str,
    rating: str,
    interval_before: int,
    interval_after: int,
    ease_factor_after: float,
    user_id: str = "u-demo"
) -> None:
    """
    Appends a new review log entry to review_history.csv.
    """
    history_df = load_history(user_id=None)
    new_entry = {
        "history_id": f"h-{uuid.uuid4().hex[:6]}",
        "user_id": user_id,
        "word_id": word_id,
        "word": word,
        "rating": rating.lower(),
        "interval_before": int(interval_before),
        "interval_after": int(interval_after),
        "ease_factor_after": round(float(ease_factor_after), 2),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    updated_df = pd.concat([history_df, pd.DataFrame([new_entry])], ignore_index=True)
    updated_df.to_csv(HISTORY_FILE, index=False)


def add_word_to_storage(word_data: Dict[str, Any], user_id: str = "u-demo") -> Dict[str, Any]:
    """
    Adds a new word entry to vocabulary.csv for the specified user.
    """
    all_df = load_vocabulary(user_id=None)
    user_words = all_df[all_df["user_id"] == user_id] if not all_df.empty else pd.DataFrame()
    
    if not user_words.empty:
        existing = user_words[user_words["word"].str.lower() == word_data["word"].strip().lower()]
        if not existing.empty:
            raise ValueError(f"The word '{word_data['word']}' is already in your vocabulary collection!")

    new_id = word_data.get("id") or f"v-{uuid.uuid4().hex[:6]}"
    today_str = date.today().isoformat()

    entry = {
        "id": new_id,
        "user_id": user_id,
        "word": word_data.get("word", "").strip().title(),
        "meaning": word_data.get("meaning", "").strip(),
        "explanation": word_data.get("explanation", "").strip(),
        "mnemonic": word_data.get("mnemonic", "").strip(),
        "example": word_data.get("example", "").strip(),
        "synonyms": word_data.get("synonyms", "").strip(),
        "antonyms": word_data.get("antonyms", "").strip(),
        "difficulty": word_data.get("difficulty", "Medium").strip(),
        "part_of_speech": word_data.get("part_of_speech", "Word").strip(),
        "review_count": int(word_data.get("review_count", 0)),
        "ease_factor": float(word_data.get("ease_factor", 2.5)),
        "interval": int(word_data.get("interval", 0)),
        "last_reviewed": word_data.get("last_reviewed", ""),
        "next_review_date": word_data.get("next_review_date", today_str),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    all_df = pd.concat([all_df, pd.DataFrame([entry])], ignore_index=True)
    save_all_vocabulary(all_df)
    return entry


def update_word_in_storage(word_id: str, updated_fields: Dict[str, Any]) -> None:
    """
    Updates specific fields of an existing word by ID.
    """
    df = load_vocabulary(user_id=None)
    idx = df.index[df["id"] == str(word_id)]
    if len(idx) == 0:
        raise ValueError(f"Word with ID '{word_id}' not found.")

    row_index = idx[0]
    for key, value in updated_fields.items():
        if key in df.columns:
            df.at[row_index, key] = value

    save_all_vocabulary(df)


def delete_word_from_storage(word_id: str) -> None:
    """
    Removes a word from vocabulary.csv.
    """
    df = load_vocabulary(user_id=None)
    df = df[df["id"] != str(word_id)]
    save_all_vocabulary(df)


def reset_user_data(user_id: str = "u-demo") -> None:
    """
    Resets the specified user's vocabulary and history to fresh sample seeds.
    """
    all_vocab = load_vocabulary(user_id=None)
    all_vocab = all_vocab[all_vocab["user_id"] != str(user_id)]
    new_vocab = get_default_vocabulary_seed(str(user_id))
    updated_vocab = pd.concat([all_vocab, pd.DataFrame(new_vocab)], ignore_index=True)
    save_all_vocabulary(updated_vocab)

    all_hist = load_history(user_id=None)
    all_hist = all_hist[all_hist["user_id"] != str(user_id)]
    new_hist = get_default_history_seed(str(user_id))
    updated_hist = pd.concat([all_hist, pd.DataFrame(new_hist)], ignore_index=True)
    updated_hist.to_csv(HISTORY_FILE, index=False)
