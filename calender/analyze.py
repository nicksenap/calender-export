"""Analyze calendar events using LLM."""

from datetime import datetime

import pandas as pd
from litellm import completion


def load_events(csv_path: str) -> pd.DataFrame:
    """Load events from CSV file."""
    return pd.read_csv(csv_path, parse_dates=["start", "end", "created", "last_modified"])


def filter_events(
    df: pd.DataFrame,
    calendars: list[str] | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> pd.DataFrame:
    """Filter events by calendar and date range."""
    filtered = df.copy()

    if calendars:
        filtered = filtered[filtered["calendar"].isin(calendars)]

    if start_date:
        start_ts = pd.Timestamp(start_date, tz="UTC")
        filtered = filtered[filtered["start"] >= start_ts]

    if end_date:
        end_ts = pd.Timestamp(end_date, tz="UTC")
        filtered = filtered[filtered["start"] <= end_ts]

    return filtered


def summarize_events(df: pd.DataFrame, max_events: int = 500) -> str:
    """Create a text summary of events for LLM context."""
    df_sorted = df.sort_values("start", ascending=False).head(max_events)

    lines = []
    for _, row in df_sorted.iterrows():
        start = row["start"].strftime("%Y-%m-%d %H:%M") if pd.notna(row["start"]) else "?"
        summary = row["summary"] or "(no title)"
        calendar = row["calendar"]
        location = f" @ {row['location']}" if row.get("location") else ""
        lines.append(f"- [{start}] {summary}{location} ({calendar})")

    return "\n".join(lines)


def analyze(
    csv_path: str,
    prompt: str | None = None,
    model: str = "gemini/gemini-2.0-flash",
    calendars: list[str] | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    max_events: int = 500,
) -> str:
    """Analyze calendar events using LLM via litellm."""
    df = load_events(csv_path)
    df = filter_events(df, calendars=calendars, start_date=start_date, end_date=end_date)

    if df.empty:
        return "No events found matching the filters."

    events_summary = summarize_events(df, max_events=max_events)

    default_prompt = """Analyze my calendar events and provide insights:
1. What patterns do you see in how I spend my time?
2. What are the main categories of activities?
3. Any suggestions for better time management?
4. Notable trends or observations?

Be concise and actionable."""

    user_prompt = prompt or default_prompt

    response = completion(
        model=model,
        messages=[
            {
                "role": "user",
                "content": f"""Here are my calendar events:

{events_summary}

{user_prompt}""",
            }
        ],
    )

    return response.choices[0].message.content
