"""
AI Module for Vocabulary Enrichment & Mnemonics Generation.
Integrates with OpenAI API with graceful fallback heuristics when an API key is not supplied.
"""

import os
import json
import random
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv

load_dotenv()


FALLBACK_QUOTES = [
    {"quote": "Language is the road map of a culture. It tells you where its people come from and where they are going.", "author": "Rita Mae Brown"},
    {"quote": "The limits of my language mean the limits of my world.", "author": "Ludwig Wittgenstein"},
    {"quote": "Words are, in my not-so-humble opinion, our most inexhaustible source of magic.", "author": "J.K. Rowling"},
    {"quote": "A vocabulary of truth and simplicity will be of service throughout your life.", "author": "Winston Churchill"},
    {"quote": "One forgets words as one forgets names. One's vocabulary needs constant fertilizing or it will die.", "author": "Evelyn Waugh"},
    {"quote": "Continuous learning is the minimum requirement for success in any field.", "author": "Brian Tracy"},
    {"quote": "Repetition is the mother of learning, the father of action, which makes it the architect of accomplishment.", "author": "Zig Ziglar"},
]

FALLBACK_WORD_OF_DAY = [
    {
        "word": "Petrichor",
        "meaning": "A pleasant, distinctive smell that frequently accompanies the first rain after a long period of warm, dry weather.",
        "explanation": "The earthly, soothing scent you smell right when fresh raindrops hit dry soil.",
        "mnemonic": "Think 'Petri (rock) + Ichor (fluid of Greek gods)' — the divine earthy fragrance rising from dry stone after rain!",
        "example": "After months of summer heat, the morning petrichor filled the countryside with refreshing calm.",
        "difficulty": "Medium",
        "part_of_speech": "Noun"
    },
    {
        "word": "Sonorous",
        "meaning": "Capable of producing a deep, rich, or resonant ringing sound.",
        "explanation": "Having an impressively full and deep sound, like a temple bell or a theater actor's voice.",
        "mnemonic": "Think 'Sonar + Sound' — sound so deep and resonant that it echoes like underwater sonar.",
        "example": "The orator's sonorous voice carried effortlessly to the back of the massive auditorium.",
        "difficulty": "Medium",
        "part_of_speech": "Adjective"
    },
    {
        "word": "Equanimity",
        "meaning": "Mental calmness, composure, and evenness of temper, especially in a difficult situation.",
        "explanation": "Staying completely cool, balanced, and composed when chaos happens around you.",
        "mnemonic": "Think 'Equal + Mind' (Equa-nimity) — keeping your mind equally balanced and calm at all times.",
        "example": "He accepted both victories and setbacks with equal equanimity.",
        "difficulty": "Hard",
        "part_of_speech": "Noun"
    }
]


def get_active_api_key(custom_key: Optional[str] = None) -> Optional[str]:
    """
    Retrieves the OpenAI API key from user input, .env, or Streamlit secrets.
    """
    if custom_key and custom_key.strip():
        return custom_key.strip()
    
    env_key = os.getenv("OPENAI_API_KEY")
    if env_key and env_key.strip() and not env_key.startswith("your_"):
        return env_key.strip()
    
    return None


def generate_vocab_details(
    word: str,
    user_meaning: Optional[str] = None,
    api_key: Optional[str] = None,
    model_name: str = "gpt-4o-mini"
) -> Dict[str, Any]:
    """
    Calls OpenAI to generate meaning, simple explanation, mnemonic, example sentence,
    synonyms, antonyms, difficulty, and part of speech.
    Falls back gracefully to heuristics if API key is not configured or an error occurs.
    """
    word_clean = word.strip().title()
    active_key = get_active_api_key(api_key)

    if active_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=active_key)

            prompt = f"""
You are an expert linguistics coach and memory master. Generate educational information for the vocabulary word: "{word_clean}".
{f'User provided clue/meaning: "{user_meaning}"' if user_meaning else ''}

Return ONLY a valid JSON object matching this schema without markdown code fences:
{{
  "word": "{word_clean}",
  "meaning": "A clear, precise dictionary definition (1 sentence)",
  "explanation": "A simple, beginner-friendly explanation or analogy (1-2 sentences)",
  "mnemonic": "A clever, vivid phonetic or visual mnemonic device to effortlessly remember the meaning (e.g. 'Think sound-alike X + visual image Y')",
  "example": "A natural, modern example sentence illustrating the word in context",
  "synonyms": "3-4 comma-separated synonyms",
  "antonyms": "2-3 comma-separated antonyms",
  "difficulty": "Easy, Medium, or Hard",
  "part_of_speech": "Noun, Verb, Adjective, Adverb, etc."
}}
"""
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are a vocabulary tutor that outputs strictly raw JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content.strip()
            data = json.loads(content)
            data["word"] = word_clean
            data["source"] = "AI (OpenAI)"
            return data

        except Exception as e:
            # Fall back to heuristic generation with a note
            fallback = _generate_heuristic_vocab(word_clean, user_meaning)
            fallback["source"] = f"Offline Heuristic (OpenAI Notice: {str(e)[:40]}...)"
            return fallback

    # Offline / Heuristic mode
    fallback = _generate_heuristic_vocab(word_clean, user_meaning)
    fallback["source"] = "Offline Heuristic"
    return fallback


def _generate_heuristic_vocab(word: str, user_meaning: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates sensible fallback data when OpenAI API is unavailable.
    """
    meaning = user_meaning if user_meaning and user_meaning.strip() else f"The quality, state, or action characterized by {word.lower()}."
    
    # Sound-alike mnemonic builder
    prefix = word[:4].capitalize()
    mnemonic = f"Think '{prefix}' — link the unique sound of '{word}' with its core meaning: {meaning.lower().rstrip('.')}."
    example = f"Mastering the usage of '{word}' significantly elevated the clarity and depth of her writing."
    
    # Determine approximate difficulty by word length
    length = len(word)
    difficulty = "Easy" if length <= 6 else ("Medium" if length <= 9 else "Hard")
    
    return {
        "word": word,
        "meaning": meaning,
        "explanation": f"A distinctive term ({word}) used to express {meaning.lower().rstrip('.')}.",
        "mnemonic": mnemonic,
        "example": example,
        "synonyms": f"{word.lower()}-like, expressive, notable",
        "antonyms": "unremarkable, standard",
        "difficulty": difficulty,
        "part_of_speech": "Adjective/Noun",
    }


def generate_motivational_quote(api_key: Optional[str] = None) -> Dict[str, str]:
    """
    Returns an inspiring learning quote from OpenAI or curated quotes.
    """
    active_key = get_active_api_key(api_key)
    if active_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=active_key)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a motivational scholar. Return strictly raw JSON: {\"quote\": \"...\", \"author\": \"...\"}"},
                    {"role": "user", "content": "Give me one powerful, inspiring quote about language, vocabulary, memory, or lifelong learning."}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            return json.loads(resp.choices[0].message.content.strip())
        except Exception:
            pass

    return random.choice(FALLBACK_QUOTES)


def generate_word_of_the_day(api_key: Optional[str] = None) -> Dict[str, Any]:
    """
    Returns a featured Word of the Day.
    """
    active_key = get_active_api_key(api_key)
    if active_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=active_key)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a master lexicographer. Return strictly raw JSON."},
                    {"role": "user", "content": "Generate a unique, fascinating English 'Word of the Day' with schema: {\"word\": \"...\", \"meaning\": \"...\", \"explanation\": \"...\", \"mnemonic\": \"...\", \"example\": \"...\", \"difficulty\": \"Medium\", \"part_of_speech\": \"...\"}"}
                ],
                temperature=0.85,
                response_format={"type": "json_object"}
            )
            data = json.loads(resp.choices[0].message.content.strip())
            return data
        except Exception:
            pass

    return random.choice(FALLBACK_WORD_OF_DAY)


def generate_quiz_question(
    target_word: Dict[str, Any],
    all_words: List[Dict[str, Any]],
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generates a multiple choice quiz question for the target word.
    Uses OpenAI if available, or constructs a smart distractor set from existing words.
    """
    word_text = target_word.get("word", "")
    correct_meaning = target_word.get("meaning", "")

    # Distractor pool from other vocabulary words
    other_meanings = [
        w.get("meaning", "") for w in all_words
        if w.get("word", "").lower() != word_text.lower() and w.get("meaning")
    ]
    
    if len(other_meanings) >= 3:
        distractors = random.sample(other_meanings, 3)
    else:
        distractors = [
            "To gradually diminish in power, value, or intensity over time.",
            "Characterized by excessive hesitation or reluctance to act.",
            "Displaying an unusually bright or vivid radiance in the dark."
        ]

    options = [correct_meaning] + distractors[:3]
    random.shuffle(options)
    correct_index = options.index(correct_meaning)

    return {
        "word": word_text,
        "question": f"What is the correct meaning of the word **{word_text}**?",
        "options": options,
        "correct_index": correct_index,
        "explanation": f"**{word_text}**: {correct_meaning}\n\n💡 *Mnemonic Recall:* {target_word.get('mnemonic', '')}"
    }
