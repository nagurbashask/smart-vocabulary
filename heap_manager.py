"""
Min-Heap Priority Queue Manager for Vocabulary Review Scheduling.
Uses Python's built-in `heapq` module to prioritize words with the earliest review dates.
"""

import heapq
from datetime import date, datetime
from typing import List, Dict, Any, Optional
import pandas as pd


class VocabHeapManager:
    """
    Manages a Min-Heap of vocabulary words ordered primarily by `next_review_date`
    and secondarily by `interval` (lower interval = higher urgency).
    """

    def __init__(self):
        # Heap elements: (next_review_date_str, priority_urgency, word_id, word_dict)
        self.heap: List[tuple] = []
        self.word_map: Dict[str, Dict[str, Any]] = {}

    def build_heap(self, df: pd.DataFrame) -> None:
        """
        Builds / resets the min-heap from a Pandas DataFrame.
        """
        self.heap.clear()
        self.word_map.clear()

        if df is None or df.empty:
            return

        for _, row in df.iterrows():
            word_dict = row.to_dict()
            self.push_word(word_dict)

    def _make_heap_item(self, word_dict: Dict[str, Any]) -> tuple:
        """
        Constructs a priority tuple for the min-heap.
        Tuple format: (next_review_date, urgency_score, word_id, word_dict)
        Urgency score: smaller is higher priority (e.g. interval).
        """
        word_id = str(word_dict.get("id", word_dict.get("word", "")))
        next_review = str(word_dict.get("next_review_date", date.today().isoformat()))
        interval = int(word_dict.get("interval", 1))
        ease = float(word_dict.get("ease_factor", 2.5))
        
        # Urgency: words with lower intervals and lower ease factors are prioritized
        urgency_score = round(interval * ease, 3)

        return (next_review, urgency_score, word_id, word_dict)

    def push_word(self, word_dict: Dict[str, Any]) -> None:
        """
        Pushes a new word into the min-heap.
        """
        word_id = str(word_dict.get("id", word_dict.get("word", "")))
        self.word_map[word_id] = word_dict
        item = self._make_heap_item(word_dict)
        heapq.heappush(self.heap, item)

    def peek_earliest(self) -> Optional[Dict[str, Any]]:
        """
        O(1) peek at the word with the earliest due date.
        """
        if not self.heap:
            return None
        return self.heap[0][3]

    def get_due_words(self, target_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """
        Returns all words due on or before `target_date` (defaults to today),
        sorted in order of priority (earliest due date, highest urgency).
        """
        if target_date is None:
            target_date = date.today()

        target_date_str = target_date.isoformat()
        
        # Make a copy of heap elements to pop without mutating main state if desired,
        # or filter and sort heap items
        due_items = [
            item for item in self.heap
            if item[0] <= target_date_str
        ]
        
        # Sort by heap priority: (next_review_date, urgency_score)
        due_items.sort(key=lambda x: (x[0], x[1]))
        return [item[3] for item in due_items]

    def get_due_count(self, target_date: Optional[date] = None) -> int:
        """
        Returns the count of words due today or earlier.
        """
        return len(self.get_due_words(target_date))

    def get_upcoming_schedule(self, days: int = 7, base_date: Optional[date] = None) -> Dict[str, int]:
        """
        Calculates review word distribution for the next `days` days.
        """
        if base_date is None:
            base_date = date.today()

        from datetime import timedelta
        schedule = {}
        for i in range(days):
            day_date = base_date + timedelta(days=i)
            day_str = day_date.isoformat()
            count = sum(1 for item in self.heap if item[0] == day_str)
            schedule[day_str] = count

        return schedule

    def update_word(self, word_dict: Dict[str, Any]) -> None:
        """
        Updates a word in the heap by rebuilding or replacing.
        """
        word_id = str(word_dict.get("id", word_dict.get("word", "")))
        self.word_map[word_id] = word_dict
        
        # Rebuild heap with updated word mapping
        self.heap = [
            self._make_heap_item(w)
            for w in self.word_map.values()
        ]
        heapq.heapify(self.heap)

    def size(self) -> int:
        return len(self.heap)
