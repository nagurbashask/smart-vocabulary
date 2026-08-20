# 🧠 Smart Vocabulary Trainer with Spaced Repetition + AI Mnemonics

A modern, portfolio-ready **Streamlit** web application designed to help learners acquire and permanently retain high-level English vocabulary using **AI-generated mnemonics** and an **SM-2 Spaced Repetition System (SRS)** driven by a **Min-Heap (`heapq`)** priority queue.

---

## 🌟 Key Features

1. **🔐 User Authentication & Multi-Account Management**
   - Secure salted SHA-256 password hashing.
   - **Login & Registration UI**: Create individual user accounts or use the built-in One-Click Demo Account (`demo_user` / `demo123`).
   - Isolated user wordbooks, personalized streaks, study history, and achievement badges.
   - Auto-seeds a rich 12-word vocabulary collection upon new account creation.

2. **🏠 Interactive Home Dashboard**
   - Personalized user greeting (`Welcome, [Name]!`) with account profile chip in sidebar.
   - Live metrics: Total Words, Words Due Today, Consecutive Streak (🔥), Retention Accuracy (%), and Total Reviews.
   - **Word of the Day**: Curated or AI-generated daily word with full definition, audio pronunciation, and one-click add to Wordbook.
   - **Achievement Badges**: Gamified badges tracking word milestones, streak records, and SRS maturity levels.
   - **Daily Motivational Quotes**: Inspiring quotes about linguistics, memory, and lifelong learning.

2. **🧠 Spaced Repetition Engine with Min-Heap (`heapq`)**
   - Implements an enhanced **SuperMemo-2 (SM-2)** algorithm.
   - Priority queue scheduling with Python's built-in `heapq` module ($O(1)$ earliest due lookup, $O(\log N)$ inserts).
   - Rating actions:
     - **🟢 Easy**: Significantly expands review interval and boosts ease factor.
     - **🟡 Medium**: Moderate interval expansion.
     - **🔴 Hard**: Resets interval to 1 day for immediate next-day reinforcement.

3. **✨ AI-Powered Mnemonics & Explanations**
   - Connects to OpenAI (`gpt-4o-mini` / `gpt-3.5-turbo`) to automatically generate:
     - Precise dictionary meanings & simplified explanations
     - Vivid phonetic and visual mnemonic recall devices
     - Natural context example sentences
     - Synonyms, antonyms, difficulty ratings, and parts of speech
   - **Built-in Offline Heuristic Fallback**: Runs out-of-the-box even without an OpenAI API key!

4. **🔊 Audio Pronunciation**
   - In-browser crystal-clear native speech synthesis button for every word.

5. **🎯 Interactive AI Quiz Challenge**
   - 5-question dynamic multiple-choice quiz using distractors from your own vocabulary list and AI explanations with mnemonic memory prompts.

6. **🔍 Search & Wordbook Manager**
   - Full-text search across words, definitions, mnemonics, and synonyms.
   - Filter by Difficulty (Easy/Medium/Hard) and SRS Mastery Stages (New, Learning, Young, Mature).
   - Export wordbook to **CSV**, **JSON**, or formatted **Markdown**.

7. **📊 Analytics & Visualizations (Matplotlib)**
   - **Learning Curve**: Cumulative words added and reviews completed over time.
   - **Daily Review Activity**: Bar chart of review volume over the past 7 days.
   - **Response Distribution & Retention Donut**: Easy / Medium / Hard breakdown.
   - **SRS Mastery Stages**: Distribution across New, Learning, Young, and Mature words.
   - **7-Day Review Forecast**: Visual forecast of upcoming review workload.

---

## 🏗️ Project Structure

```text
smart_vocab_trainer/
│
├── app.py                  # Main Streamlit application with navigation & UI layout
├── ai.py                   # OpenAI API client & offline heuristic fallbacks
├── spaced_repetition.py    # SM-2 Spaced Repetition calculation logic
├── heap_manager.py         # Priority Queue with Min-Heap (heapq) for due words scheduling
├── storage.py              # CSV persistence for vocabulary & review history with auto-seeding
├── charts.py               # Polished Matplotlib analytics visualizations
├── utils.py                # Audio TTS helper, streak & badge gamification, CSS injection
├── vocabulary.csv          # Vocabulary dataset
├── review_history.csv      # Timestamped SRS review logs
├── requirements.txt        # Python package dependencies
├── .env.example            # Sample environment variables
└── README.md               # Project documentation
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+ installed

### 2. Installation
Clone or navigate to the project directory and install dependencies:

```bash
pip install -r requirements.txt
```

### 3. (Optional) Configure OpenAI API Key
Create a `.env` file from `.env.example` or set your API key in the app's **Settings & API** tab:

```env
OPENAI_API_KEY=sk-your-openai-api-key
```
*(Note: If no API key is provided, the app will seamlessly run in offline heuristic mode!)*

### 4. Run the Application

```bash
streamlit run app.py
```

The application will open automatically in your browser at `http://localhost:8501`.

---

## 🧪 Spaced Repetition Algorithm Details

| Response | Interval Multiplier | Ease Factor Delta | Next Due Date |
| :--- | :--- | :--- | :--- |
| **Easy** | $Interval \times EaseFactor \times 1.3$ | $+0.15$ (max 3.2) | $Today + Interval$ |
| **Medium** | $Interval \times EaseFactor$ | Unchanged | $Today + Interval$ |
| **Hard** | Reset to $1\text{ day}$ | $-0.20$ (min 1.3) | $Today + 1\text{ day}$ |

---

## 📜 License
MIT License. Built for learning and portfolio demonstration.
