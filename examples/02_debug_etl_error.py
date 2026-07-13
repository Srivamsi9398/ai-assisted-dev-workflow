"""
Example 2: Debugging an ETL Pipeline Error with AI Assistance
=============================================================

Scenario:
    My ETL pipeline failed at the transform step with a cryptic pandas
    error: "ValueError: cannot convert float NaN to integer". The pipeline
    had been running fine for weeks. I used Claude Code to diagnose it.

What I did:
    1. Pasted the full traceback and the transform function into Claude Code
    2. Asked: "Why is this failing now when it worked before?"
    3. Got a diagnosis in 30 seconds that would have taken me 20 minutes

What AI identified:
    - The API started returning null values for wind_speed on certain hours
    - My code was casting wind_speed to int without handling nulls first
    - The fix: add fillna(0) BEFORE the type cast, not after

What I did differently than AI suggested:
    - AI suggested fillna(0) globally on the entire DataFrame
    - I only applied it to wind_speed because filling temperature with 0
      would create false data (0 degrees is a real temperature, not missing)
    - I added a quality flag column instead of silently filling nulls

Lesson:
    AI is fast at pattern-matching error messages to known fixes.
    But it does not understand your data domain. A null wind speed and
    a null temperature require different handling strategies. The engineer
    decides which — not the AI.
"""

import pandas as pd


def transform_broken(raw_data):
    """The version that broke — casting before null handling."""
    df = pd.DataFrame(raw_data)
    df["wind_speed"] = df["wind_speed"].astype(int)  # Crashes on NaN
    return df


def transform_fixed(raw_data):
    """
    Fixed version: handle nulls BEFORE casting, with domain-aware logic.

    - wind_speed null -> fill with 0 (calm wind is a safe assumption)
    - temperature null -> DO NOT fill with 0 (0 degrees is meaningful)
    - Instead, flag null temperatures for manual review
    """
    df = pd.DataFrame(raw_data)

    # Track nulls before filling
    df["wind_null_flag"] = df["wind_speed"].isna()
    df["temp_null_flag"] = df["temperature"].isna()

    # Domain-aware null handling
    df["wind_speed"] = df["wind_speed"].fillna(0).astype(int)
    # Temperature: forward-fill from previous hour (more realistic than 0)
    df["temperature"] = df["temperature"].ffill()

    # Quality flag for downstream consumers
    df["quality"] = "OK"
    df.loc[df["wind_null_flag"], "quality"] = "WIND_IMPUTED"
    df.loc[df["temp_null_flag"], "quality"] = "TEMP_IMPUTED"

    return df


# ---- Demo ----
if __name__ == "__main__":
    # Simulated API data with nulls (the kind that broke production)
    sample = {
        "timestamp": ["2026-07-01 00:00", "2026-07-01 01:00",
                       "2026-07-01 02:00", "2026-07-01 03:00"],
        "temperature": [22.5, None, 19.8, 18.5],
        "wind_speed": [12.0, 8.5, None, 25.0],
    }

    print("=== BROKEN VERSION ===")
    try:
        transform_broken(sample)
    except ValueError as e:
        print(f"Crashed: {e}")

    print("\n=== FIXED VERSION ===")
    result = transform_fixed(sample)
    print(result.to_string(index=False))
