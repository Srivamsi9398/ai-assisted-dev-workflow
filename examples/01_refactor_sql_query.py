"""
Example 1: Refactoring a SQL Query with AI Assistance
=====================================================

Scenario:
    A teammate wrote a working but messy SQL query that pulls daily active
    users per region. It runs in 45 seconds on production data. I used
    Claude Code to refactor it for readability and performance.

What I did:
    1. Pasted the original query into Claude Code
    2. Asked: "Refactor this for readability. Then suggest index changes
       to make it faster."
    3. Reviewed every suggestion before accepting

What AI helped with:
    - Replacing nested subqueries with CTEs for readability
    - Identifying a missing composite index
    - Suggesting EXISTS instead of IN for the filter clause

What I changed after AI review:
    - AI suggested removing the WHERE clause entirely for "simplicity"
      but that would have changed the business logic. I kept it.
    - AI named a CTE "data" — I renamed it to "daily_logins" because
      generic names make code harder to maintain.

Lesson:
    AI is excellent at mechanical refactoring (restructuring without
    changing logic). It is unreliable at understanding business intent.
    Always diff the before/after and verify row counts match.
"""


# ---- BEFORE: Original query (working but hard to read) ----

ORIGINAL_QUERY = """
SELECT region, COUNT(DISTINCT user_id) as dau
FROM events
WHERE event_date = CURRENT_DATE
AND user_id IN (
    SELECT user_id FROM users
    WHERE status = 'active'
    AND created_at < CURRENT_DATE - INTERVAL '30 days'
)
AND event_type IN (
    SELECT event_type FROM event_config
    WHERE counts_as_active = true
)
GROUP BY region
ORDER BY dau DESC;
"""


# ---- AFTER: Refactored with CTEs (same logic, readable) ----

REFACTORED_QUERY = """
WITH active_users AS (
    -- Users who signed up more than 30 days ago and are currently active
    SELECT user_id
    FROM users
    WHERE status = 'active'
      AND created_at < CURRENT_DATE - INTERVAL '30 days'
),

qualifying_events AS (
    -- Event types that count toward "daily active" definition
    SELECT event_type
    FROM event_config
    WHERE counts_as_active = true
),

daily_logins AS (
    -- Today's events, filtered to active users and qualifying types
    SELECT
        e.region,
        e.user_id
    FROM events e
    WHERE e.event_date = CURRENT_DATE
      AND EXISTS (SELECT 1 FROM active_users au WHERE au.user_id = e.user_id)
      AND EXISTS (SELECT 1 FROM qualifying_events qe WHERE qe.event_type = e.event_type)
)

SELECT
    region,
    COUNT(DISTINCT user_id) AS dau
FROM daily_logins
GROUP BY region
ORDER BY dau DESC;
"""


# ---- INDEX RECOMMENDATION (from AI, validated by me) ----

INDEX_SUGGESTIONS = """
-- These indexes support the refactored query:
CREATE INDEX idx_events_date_user ON events(event_date, user_id, region);
CREATE INDEX idx_users_status_created ON users(status, created_at);

-- Why this order:
--   Equality predicate first (event_date, status)
--   Range predicate last (created_at)
--   Covering columns included (user_id, region) to avoid table lookups
"""


if __name__ == "__main__":
    print("=== BEFORE ===")
    print(ORIGINAL_QUERY)
    print("=== AFTER ===")
    print(REFACTORED_QUERY)
    print("=== INDEX SUGGESTIONS ===")
    print(INDEX_SUGGESTIONS)
