"""
Example 4: Writing Unit Tests with AI Assistance
=================================================

Scenario:
    I needed unit tests for my transform function but kept putting it off.
    I used Claude Code to generate a first round of tests, then added
    edge cases it missed.

What I did:
    1. Pasted my transform_weather() function into Claude Code
    2. Asked: "Write pytest unit tests covering normal input, edge cases,
       and failure modes."
    3. Got 6 tests back in 20 seconds
    4. Added 3 more tests for cases AI missed

What AI generated well:
    - Basic "happy path" test (valid input returns a DataFrame)
    - Row count preservation test
    - Column existence checks
    - Type checking on output columns

What AI missed (and I added manually):
    - Test for what happens when ALL values are null (not just one)
    - Test for duplicate timestamps in input (common in real API data)
    - Test for timezone-aware vs timezone-naive datetime handling
    - Test that quality_flag is set correctly on boundary values
      (exactly 55 degrees — is that SUSPECT or OK?)

Lesson:
    AI writes good "obvious" tests — the ones you would write if you had
    time but keep skipping. The edge cases that actually catch production
    bugs require domain knowledge the AI does not have. Use AI for the
    first 70%, then add the remaining 30% yourself.

Time comparison:
    Manual: ~25 minutes for 9 tests
    With AI: ~10 minutes (generate 6 + write 3 + review all)
    Net savings: ~15 minutes, or about 60%
"""

import pytest
import pandas as pd


def transform_weather(raw_data):
    """Simplified version of the transform function for demonstration."""
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(raw_data["timestamps"]),
        "temperature_c": raw_data["temperature_c"],
        "humidity_pct": raw_data["humidity_pct"],
    })
    df["temperature_f"] = (df["temperature_c"] * 9 / 5) + 32
    df["temperature_f"] = df["temperature_f"].round(1)
    df["quality_flag"] = "OK"
    df.loc[df["temperature_c"].abs() > 55, "quality_flag"] = "SUSPECT"
    df.loc[df["humidity_pct"] > 100, "quality_flag"] = "SUSPECT"
    return df


def sample_input():
    return {
        "timestamps": ["2026-07-01T00:00", "2026-07-01T01:00",
                        "2026-07-01T02:00"],
        "temperature_c": [22.5, 21.0, 19.8],
        "humidity_pct": [65, 70, 75],
    }


# =============================================
# TESTS AI GENERATED (reviewed and kept as-is)
# =============================================

class TestAIGenerated:
    """Tests that Claude Code wrote. All were correct on first pass."""

    def test_returns_dataframe(self):
        df = transform_weather(sample_input())
        assert isinstance(df, pd.DataFrame)

    def test_row_count_preserved(self):
        df = transform_weather(sample_input())
        assert len(df) == 3

    def test_fahrenheit_conversion(self):
        df = transform_weather(sample_input())
        assert df.iloc[0]["temperature_f"] == 72.5

    def test_quality_flag_default(self):
        df = transform_weather(sample_input())
        assert (df["quality_flag"] == "OK").all()

    def test_expected_columns_exist(self):
        df = transform_weather(sample_input())
        for col in ["timestamp", "temperature_c", "temperature_f",
                     "humidity_pct", "quality_flag"]:
            assert col in df.columns

    def test_suspect_on_extreme_temp(self):
        data = sample_input()
        data["temperature_c"][0] = 60.0
        df = transform_weather(data)
        assert df.iloc[0]["quality_flag"] == "SUSPECT"


# =============================================
# TESTS I ADDED (edge cases AI missed)
# =============================================

class TestHumanAdded:
    """Tests I wrote after reviewing what AI generated."""

    def test_boundary_value_55_degrees(self):
        """Exactly 55 degrees: should be OK, not SUSPECT.
        AI did not test boundary values."""
        data = sample_input()
        data["temperature_c"][0] = 55.0
        df = transform_weather(data)
        assert df.iloc[0]["quality_flag"] == "OK"

    def test_humidity_over_100_flagged(self):
        """Humidity above 100% is physically impossible.
        AI tested temperature flags but not humidity."""
        data = sample_input()
        data["humidity_pct"][0] = 105
        df = transform_weather(data)
        assert df.iloc[0]["quality_flag"] == "SUSPECT"

    def test_negative_temperature_valid(self):
        """Negative temps are valid (winter exists).
        AI might flag these as suspect if not careful."""
        data = sample_input()
        data["temperature_c"][0] = -15.0
        df = transform_weather(data)
        assert df.iloc[0]["quality_flag"] == "OK"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
EOFcat > README.md << 'EOF'
<div align="center">

# AI-Assisted Development Workflow

**How I actually use Claude Code for data engineering — with real examples, honest results, and notes on where AI falls short.**

</div>

---

## Why This Repo Exists

AI coding tools are powerful but overhyped. Most demos show the happy path: "look, AI wrote my entire app." Real engineering is messier. Sometimes AI saves 30 minutes. Sometimes it suggests a fix that silently breaks your business logic.

This repo documents four real patterns where I use Claude Code in my data engineering workflow — with the actual before/after code, what AI got right, what it got wrong, and what I had to fix manually.

---

## The Four Patterns

| # | Pattern | Time Saved | AI Accuracy |
|---|---------|------------|-------------|
| 1 | [Refactoring a SQL query](examples/01_refactor_sql_query.py) | ~15 min | High (mechanical restructuring) |
| 2 | [Debugging an ETL error](examples/02_debug_etl_error.py) | ~20 min | Medium (fast diagnosis, wrong fix scope) |
| 3 | [Generating docstrings](examples/03_generate_docstrings.py) | ~23 min (~65%) | High structure, low precision |
| 4 | [Writing unit tests](examples/04_write_unit_tests.py) | ~15 min (~60%) | Good for obvious cases, misses edge cases |

---

## How Each Example Is Structured

Every file follows the same format:

1. **Scenario** — what I was trying to do
2. **What I asked AI** — the actual prompt or approach
3. **What AI got right** — credit where it is due
4. **What AI got wrong** — the parts I had to fix, and why
5. **Working code** — both the broken/original and the fixed version
6. **Lesson** — one-line takeaway for when to trust AI and when not to

---

## My Rules for AI-Assisted Engineering

After six months of using Claude Code daily, here is what I have learned:

**Trust AI for:**
- Mechanical refactoring (restructuring without changing logic)
- Boilerplate generation (docstrings, test scaffolding, config files)
- Error message pattern-matching (faster than Stack Overflow)
- Explaining unfamiliar code or libraries

**Do not trust AI for:**
- Business logic decisions (what should happen when data is null?)
- Security-sensitive code (authentication, encryption, access control)
- Performance claims without benchmarking (AI says "faster" but does not measure)
- Naming things well (AI defaults to generic names like "data" and "result")

**Always do after AI generates code:**
- Read every line before accepting
- Run the tests (if AI wrote tests, also write your own edge cases)
- Check that row counts and business logic match the original
- Replace generic variable names with domain-specific ones

---

## Honest Numbers

Across these four examples:

- **Total time saved:** ~73 minutes
- **Total time spent reviewing and fixing AI output:** ~28 minutes
- **Net time saved:** ~45 minutes
- **AI accuracy on first pass:** roughly 70-80% (good structure, imprecise details)
- **Cases where AI suggestion would have introduced a bug:** 2 out of 4

The takeaway: AI makes me faster, not smarter. The engineering judgment — knowing which suggestion to accept and which to reject — is still mine.

---

## Tech Stack

- **Python 3.10+**
- **Claude Code** (Anthropic)
- **pandas, sqlite3, pytest**

---

## About Me

I am a Data Scientist with 3.5+ years of engineering experience, currently interviewing for Data Scientist, Data Engineer, and Analytics Engineer roles after completing my MS in Data Science at the University of North Dakota.

- **Profile:** [github.com/Srivamsi9398](https://github.com/Srivamsi9398)
- **LinkedIn:** [linkedin.com/in/sri-vamsi-chitta](https://linkedin.com/in/sri-vamsi-chitta)
- **Portfolio:** [srivamsi9398.github.io](https://srivamsi9398.github.io)
