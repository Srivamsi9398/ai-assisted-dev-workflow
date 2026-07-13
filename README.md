# AI-Assisted Development Workflow

I have been using Claude Code almost daily for the past six months while building data pipelines, writing SQL, and debugging production issues. This repo is where I keep track of what actually works and what doesn't.

Most AI coding demos online show the happy path — "look, it wrote my whole app in 10 seconds." That has not been my experience. Sometimes it saves me 30 minutes. Sometimes it confidently suggests a fix that would have quietly broken my data. Both happen regularly.

So I started documenting it. Four real examples from my actual work, with the code I started with, what I asked AI to do, what it nailed, and where I had to step in and fix things.

---

## What's in here

Four Python files, each one a self-contained story:

**[01 — Refactoring a SQL query](examples/01_refactor_sql_query.py)**
A teammate wrote a working but ugly query. I asked Claude Code to clean it up and suggest indexes. The refactoring was solid. The index suggestions were genuinely useful. But it also tried to "simplify" away a WHERE clause that contained actual business logic. I caught it, kept the clause.

**[02 — Debugging an ETL error](examples/02_debug_etl_error.py)**
My pipeline crashed on a Tuesday after running fine for weeks. The error was a pandas NaN-to-integer cast failure. Claude Code identified the root cause in about 30 seconds (the API started returning nulls for wind speed). But its suggested fix — `fillna(0)` on the entire DataFrame — would have replaced null temperatures with zero, which is a real temperature, not a missing value. I scoped the fix to wind speed only and added quality flags instead.

**[03 — Generating docstrings](examples/03_generate_docstrings.py)**
I had 12 functions with zero documentation. Nobody wants to write docstrings by hand. I had Claude Code generate Google-style docstrings for each one, then reviewed them. The structure was consistently good. The details were consistently vague — it described everything as "processes the data" and called a file path argument a "URL." I rewrote the specifics, kept the formatting. Saved about 23 minutes total.

**[04 — Writing unit tests](examples/04_write_unit_tests.py)**
I needed tests for my transform function and kept procrastinating. Claude Code generated 6 solid tests in 20 seconds — happy path, type checks, column validation. But it missed every interesting edge case: what happens when all values are null? What about duplicate timestamps? What about boundary values (is exactly 55 degrees flagged or not)? I added 3 more tests to cover those. The AI got me started; the domain knowledge got me finished.

---

## What I have learned so far

After doing this for six months, my mental model is pretty simple:

**AI is good at:**
- Reorganizing code without changing what it does (refactoring)
- Writing the boring parts (docstrings, test scaffolding, config files)
- Matching error messages to known fixes faster than I can Google
- Explaining someone else's code when I'm reading an unfamiliar codebase

**AI is not good at:**
- Knowing what my data means (is a null temperature the same as zero? no)
- Making judgment calls about business logic
- Naming things well (everything ends up called "data" or "result")
- Knowing when its own suggestion would introduce a bug

**What I always do after AI generates something:**
- Read every line, no exceptions
- Run the tests (and if AI wrote the tests, I write a few more edge cases myself)
- Check that row counts still match before and after
- Replace any generic variable names with ones that describe what the data actually is

---

## The honest numbers

Across these four examples:

| | Time without AI | Time with AI | Saved |
|---|---|---|---|
| SQL refactor | ~20 min | ~5 min | ~15 min |
| ETL debugging | ~25 min | ~5 min | ~20 min |
| Docstrings (12 functions) | ~35 min | ~12 min | ~23 min |
| Unit tests (9 total) | ~25 min | ~10 min | ~15 min |
| **Total** | **~105 min** | **~32 min** | **~73 min** |

But here is the part most people skip: out of 4 examples, AI introduced something I had to actively reject or fix in **3 of them**. The one where it was clean on the first pass was the SQL refactoring — and that is because refactoring is mechanical. The moment business logic or domain knowledge is involved, human review is not optional.

AI makes me faster. It does not make me less careful.

---

## Running the examples

Each file is standalone. You can read them on GitHub or run them locally:

```bash
git clone https://github.com/Srivamsi9398/ai-assisted-dev-workflow.git
cd ai-assisted-dev-workflow

# Read any example
python examples/01_refactor_sql_query.py
python examples/02_debug_etl_error.py
python examples/04_write_unit_tests.py  # runs the actual pytest suite
```

Dependencies: just `pandas` and `pytest`. Install with `pip install pandas pytest`.

---

## About me

I am Sri Vamsi Chitta — recently finished my MS in Data Science at the University of North Dakota, with 3.5 years of prior engineering experience at Infosys. Currently looking for Data Scientist, Data Engineer, and Analytics Engineer roles.

- [github.com/Srivamsi9398](https://github.com/Srivamsi9398)
- [linkedin.com/in/sri-vamsi-chitta](https://linkedin.com/in/sri-vamsi-chitta)
- [srivamsi9398.github.io](https://srivamsi9398.github.io)
- srivamsi9398@gmail.com
