"""
Matplotlib Charting & Analytics Visualizations.
Generates polished, modern, high-contrast charts for vocabulary progress and SRS analytics.
"""

from datetime import date, datetime, timedelta
from typing import Dict, Any, Optional
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np


# Modern aesthetic theme colors
PALETTE = {
    "primary": "#6366F1",      # Indigo
    "secondary": "#8B5CF6",    # Purple
    "easy": "#10B981",         # Emerald green
    "medium": "#F59E0B",       # Amber
    "hard": "#EF4444",         # Red
    "accent": "#06B6D4",       # Cyan
    "bg_dark": "#1E1E2E",      # Dark card bg
    "text_dark": "#E2E8F0",    # Light text for dark bg
    "grid": "#334155",         # Slate grid
    "card_bg": "#0F172A"       # Deep navy
}


def apply_chart_theme(fig, ax):
    """
    Applies a clean, modern aesthetic styling to Matplotlib figures.
    """
    fig.patch.set_facecolor('#0E1117')
    ax.set_facecolor('#161B22')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#30363D')
    ax.spines['bottom'].set_color('#30363D')
    ax.tick_params(colors='#8B949E', labelsize=10)
    ax.xaxis.label.set_color('#E6EDF3')
    ax.yaxis.label.set_color('#E6EDF3')
    ax.title.set_color('#F0F6FC')
    ax.grid(True, linestyle='--', alpha=0.25, color='#8B949E')


def plot_learning_progress(vocab_df: pd.DataFrame, history_df: pd.DataFrame):
    """
    Plots cumulative words added & cumulative review events over time.
    """
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=100)
    apply_chart_theme(fig, ax)

    if vocab_df.empty and history_df.empty:
        ax.text(0.5, 0.5, "No activity data recorded yet.", ha="center", va="center", color="#8B949E", fontsize=12)
        return fig

    # Process vocab creation dates
    dates_vocab = []
    if not vocab_df.empty and "created_at" in vocab_df.columns:
        dates_vocab = pd.to_datetime(vocab_df["created_at"].dropna()).dt.date.tolist()

    # Process history review dates
    dates_history = []
    if not history_df.empty and "timestamp" in history_df.columns:
        dates_history = pd.to_datetime(history_df["timestamp"].dropna()).dt.date.tolist()

    all_dates = sorted(list(set(dates_vocab + dates_history)))
    if not all_dates:
        all_dates = [date.today()]

    # Generate complete date range from min date to today
    min_date = min(all_dates)
    today = date.today()
    if (today - min_date).days < 6:
        min_date = today - timedelta(days=6)

    date_range = [min_date + timedelta(days=i) for i in range((today - min_date).days + 1)]
    
    # Cumulative counts
    cum_vocab = []
    cum_reviews = []
    v_count = 0
    r_count = 0

    for d in date_range:
        v_count += sum(1 for vd in dates_vocab if vd == d)
        r_count += sum(1 for rd in dates_history if rd == d)
        cum_vocab.append(v_count)
        cum_reviews.append(r_count)

    x_labels = [d.strftime("%b %d") for d in date_range]
    x_indices = np.arange(len(date_range))

    # Plot curves with gradient area
    ax.plot(x_indices, cum_vocab, color="#6366F1", linewidth=2.8, marker="o", markersize=4, label="Total Words Added")
    ax.fill_between(x_indices, cum_vocab, color="#6366F1", alpha=0.15)

    ax.plot(x_indices, cum_reviews, color="#10B981", linewidth=2.8, marker="s", markersize=4, label="Total Reviews Completed")
    ax.fill_between(x_indices, cum_reviews, color="#10B981", alpha=0.15)

    # Subsample x ticks if too many days
    if len(x_indices) > 10:
        step = max(1, len(x_indices) // 8)
        ax.set_xticks(x_indices[::step])
        ax.set_xticklabels(x_labels[::step], rotation=25, ha="right")
    else:
        ax.set_xticks(x_indices)
        ax.set_xticklabels(x_labels, rotation=25, ha="right")

    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    ax.set_title("Learning & Review Trajectory", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Cumulative Count", fontsize=10)
    ax.legend(facecolor="#161B22", edgecolor="#30363D", labelcolor="#F0F6FC", loc="upper left")
    plt.tight_layout()
    return fig


def plot_daily_reviews(history_df: pd.DataFrame, days: int = 7):
    """
    Plots daily reviews breakdown (Easy/Medium/Hard) over the last N days.
    """
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=100)
    apply_chart_theme(fig, ax)

    today = date.today()
    date_list = [today - timedelta(days=i) for i in reversed(range(days))]
    labels = [d.strftime("%a %d") for d in date_list]

    easy_counts = []
    medium_counts = []
    hard_counts = []

    if not history_df.empty and "timestamp" in history_df.columns:
        df_copy = history_df.copy()
        df_copy["date"] = pd.to_datetime(df_copy["timestamp"]).dt.date
        
        for d in date_list:
            day_data = df_copy[df_copy["date"] == d]
            easy_counts.append(len(day_data[day_data["rating"] == "easy"]))
            medium_counts.append(len(day_data[day_data["rating"] == "medium"]))
            hard_counts.append(len(day_data[day_data["rating"] == "hard"]))
    else:
        easy_counts = [0] * days
        medium_counts = [0] * days
        hard_counts = [0] * days

    x = np.arange(len(labels))
    width = 0.55

    p1 = ax.bar(x, easy_counts, width, label="Easy", color="#10B981", alpha=0.9)
    p2 = ax.bar(x, medium_counts, width, bottom=easy_counts, label="Medium", color="#F59E0B", alpha=0.9)
    
    bottom_hard = np.array(easy_counts) + np.array(medium_counts)
    p3 = ax.bar(x, hard_counts, width, bottom=bottom_hard, label="Hard", color="#EF4444", alpha=0.9)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    ax.set_title(f"Daily Reviews by Response (Last {days} Days)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Number of Reviews", fontsize=10)
    ax.legend(facecolor="#161B22", edgecolor="#30363D", labelcolor="#F0F6FC")
    plt.tight_layout()
    return fig


def plot_response_distribution(history_df: pd.DataFrame):
    """
    Plots a donut chart representing response ratings (Easy, Medium, Hard).
    """
    fig, ax = plt.subplots(figsize=(5.5, 4.2), dpi=100)
    fig.patch.set_facecolor('#0E1117')
    ax.set_facecolor('#0E1117')

    if history_df.empty or "rating" not in history_df.columns:
        ax.text(0, 0, "No review ratings yet", ha="center", va="center", color="#8B949E", fontsize=12)
        ax.axis('off')
        return fig

    counts = history_df["rating"].str.lower().value_counts()
    easy_n = counts.get("easy", 0)
    med_n = counts.get("medium", 0)
    hard_n = counts.get("hard", 0)
    total = easy_n + med_n + hard_n

    if total == 0:
        ax.text(0, 0, "No review ratings yet", ha="center", va="center", color="#8B949E", fontsize=12)
        ax.axis('off')
        return fig

    sizes = [easy_n, med_n, hard_n]
    labels = [f"Easy ({easy_n})", f"Medium ({med_n})", f"Hard ({hard_n})"]
    colors = ["#10B981", "#F59E0B", "#EF4444"]

    # Filter out 0 slices
    valid_data = [(s, l, c) for s, l, c in zip(sizes, labels, colors) if s > 0]
    if not valid_data:
        ax.text(0, 0, "No reviews yet", ha="center", va="center", color="#8B949E")
        ax.axis('off')
        return fig

    v_sizes, v_labels, v_colors = zip(*valid_data)

    wedges, texts, autotexts = ax.pie(
        v_sizes,
        labels=v_labels,
        colors=v_colors,
        autopct='%1.1f%%',
        startangle=140,
        pctdistance=0.75,
        textprops=dict(color="#F0F6FC", fontsize=10, fontweight="bold"),
        wedgeprops=dict(width=0.45, edgecolor='#0E1117', linewidth=2)
    )

    for autotext in autotexts:
        autotext.set_color("#FFFFFF")
        autotext.set_fontsize(10)

    # Accuracy / retention rate calculation in donut center
    accuracy = round(((easy_n + med_n * 0.7) / total) * 100) if total > 0 else 0
    ax.text(0, 0, f"{accuracy}%\nRetention", ha="center", va="center", color="#F0F6FC", fontsize=12, fontweight="bold")

    ax.set_title("Response Distribution", fontsize=13, fontweight="bold", color="#F0F6FC", pad=12)
    plt.tight_layout()
    return fig


def plot_srs_stages(vocab_df: pd.DataFrame):
    """
    Plots the SRS mastery stages (New, Learning, Young, Mature).
    """
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=100)
    apply_chart_theme(fig, ax)

    stages = {"New": 0, "Learning": 0, "Young": 0, "Mature": 0}
    stage_colors = ["#6366F1", "#F59E0B", "#3B82F6", "#10B981"]

    if not vocab_df.empty:
        for _, row in vocab_df.iterrows():
            rc = int(row.get("review_count", 0))
            inv = int(row.get("interval", 0))
            if rc == 0:
                stages["New"] += 1
            elif inv <= 3:
                stages["Learning"] += 1
            elif inv <= 21:
                stages["Young"] += 1
            else:
                stages["Mature"] += 1

    stage_names = list(stages.keys())
    counts = list(stages.values())

    bars = ax.bar(stage_names, counts, color=stage_colors, width=0.5, edgecolor="#30363D", linewidth=1.2)
    
    # Add count values above bars
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha='center', va='bottom',
                    color="#F0F6FC", fontweight="bold", fontsize=11)

    ax.set_title("Spaced Repetition Mastery Stages", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Word Count", fontsize=10)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    plt.tight_layout()
    return fig


def plot_upcoming_forecast(schedule_dict: Dict[str, int]):
    """
    Plots the upcoming review forecast bar chart for the next 7 days.
    """
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=100)
    apply_chart_theme(fig, ax)

    dates = list(schedule_dict.keys())
    counts = list(schedule_dict.values())

    labels = []
    for i, d_str in enumerate(dates):
        if i == 0:
            labels.append("Today")
        elif i == 1:
            labels.append("Tomorrow")
        else:
            try:
                dt = datetime.fromisoformat(d_str)
                labels.append(dt.strftime("%a %d"))
            except Exception:
                labels.append(f"+{i}d")

    colors = ["#EF4444" if i == 0 else "#6366F1" for i in range(len(dates))]
    bars = ax.bar(labels, counts, color=colors, width=0.55, edgecolor="#30363D")

    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom',
                    color="#F0F6FC", fontweight="bold", fontsize=10)

    ax.set_title("7-Day Upcoming Review Forecast", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Words Due", fontsize=10)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    plt.tight_layout()
    return fig
