"""
Authentication & User Account Management Module.
Supports secure password hashing (SHA-256 with cryptographic salt), registration, login, and session handling.
"""

import os
import uuid
import hashlib
import secrets
from datetime import datetime
from typing import Optional, Dict, Any, Tuple
import pandas as pd

USERS_FILE = "users.csv"

USER_COLUMNS = [
    "user_id",
    "username",
    "name",
    "email",
    "password_hash",
    "salt",
    "created_at",
]


def _hash_password(password: str, salt: str) -> str:
    """
    Computes secure salted SHA-256 hash.
    """
    combined = (salt + password).encode("utf-8")
    return hashlib.sha256(combined).hexdigest()


def ensure_users_file():
    """
    Initializes users.csv with default demo account if missing.
    """
    if not os.path.exists(USERS_FILE) or os.path.getsize(USERS_FILE) == 0:
        demo_salt = secrets.token_hex(16)
        demo_hash = _hash_password("demo123", demo_salt)
        
        default_users = [
            {
                "user_id": "u-demo",
                "username": "demo_user",
                "name": "Alex Mercer",
                "email": "demo@smartvocab.ai",
                "password_hash": demo_hash,
                "salt": demo_salt,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
        ]
        df = pd.DataFrame(default_users)
        df.to_csv(USERS_FILE, index=False)


def load_users() -> pd.DataFrame:
    """
    Loads all users from users.csv.
    """
    ensure_users_file()
    try:
        df = pd.read_csv(USERS_FILE, dtype=str)
        for col in USER_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df
    except Exception:
        ensure_users_file()
        return pd.read_csv(USERS_FILE, dtype=str)


def register_user(username: str, name: str, email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Registers a new user account.
    Returns: (success: bool, message: str, user_dict: Optional[dict])
    """
    username_clean = username.strip().lower()
    email_clean = email.strip().lower()
    name_clean = name.strip().title()

    if not username_clean or len(username_clean) < 3:
        return False, "Username must be at least 3 characters long.", None
    if not email_clean or "@" not in email_clean:
        return False, "Please enter a valid email address.", None
    if not password or len(password) < 4:
        return False, "Password must be at least 4 characters long.", None

    df = load_users()
    if not df.empty:
        if (df["username"].str.lower() == username_clean).any():
            return False, f"Username '{username_clean}' is already taken. Please pick another.", None
        if (df["email"].str.lower() == email_clean).any():
            return False, f"An account with email '{email_clean}' already exists.", None

    salt = secrets.token_hex(16)
    password_hash = _hash_password(password, salt)
    user_id = f"u-{uuid.uuid4().hex[:6]}"

    new_user = {
        "user_id": user_id,
        "username": username_clean,
        "name": name_clean or username_clean.capitalize(),
        "email": email_clean,
        "password_hash": password_hash,
        "salt": salt,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    df = pd.concat([df, pd.DataFrame([new_user])], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)

    return True, "Account created successfully! Welcome to Smart Vocabulary.", new_user


def authenticate_user(username_or_email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Authenticates a user by username or email and password.
    Returns: (success: bool, message: str, user_dict: Optional[dict])
    """
    identifier = username_or_email.strip().lower()
    if not identifier:
        return False, "Please enter your username or email.", None
    if not password:
        return False, "Please enter your password.", None

    df = load_users()
    if df.empty:
        return False, "No users found in database.", None

    matched = df[(df["username"].str.lower() == identifier) | (df["email"].str.lower() == identifier)]
    if matched.empty:
        return False, "User not found. Please check your credentials or register.", None

    user_row = matched.iloc[0].to_dict()
    salt = user_row.get("salt", "")
    stored_hash = user_row.get("password_hash", "")
    computed_hash = _hash_password(password, salt)

    if computed_hash == stored_hash:
        user_info = {
            "user_id": user_row.get("user_id"),
            "username": user_row.get("username"),
            "name": user_row.get("name"),
            "email": user_row.get("email"),
        }
        return True, "Login successful!", user_info

    return False, "Incorrect password. Please try again.", None
