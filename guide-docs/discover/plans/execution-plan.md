# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** Function raises `NotImplementedError("Module 1: fill in call_gemini()")`.

**After change:** Function will:
- Apply `@retry` decorator from tenacity with 3 attempts max and exponential backoff
- Create a Gemini client with the API key from environment
- Measure start time
- Call `generate_content()` with model, message text, and system instruction config
- Extract reply text (or empty string if none)
- Read token counts from `usage_metadata`
- Calculate duration
- Return dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, raise `GeminiAPIError`

**Why only this file:** The task specifies only the body of `call_gemini()` is ours to fill. All other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) are given and must not change.

## Tests to Write

No new test files needed. All tests already exist in `tests/test_module1.py` (locked file, cannot modify):
- `test_it_returns_the_answer` - checks reply field
- `test_it_returns_the_real_token_counts` - validates token count accuracy
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - checks duration field
- `test_a_failure_is_retried` - confirms retry on failure
- `test_it_gives_up_after_three_attempts` - validates 3-attempt limit
- `test_live_gemini_answers` - manual test with real API (requires RUN_LIVE=1)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` (all 6 non-live tests must pass)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` (must return reply with token counts > 0)
3. **Integration check:** `uv run check.py` (all 7 checks must pass)

## What We Will Not Do

- **Not changing** any given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`
- **Not adding** conversation history support (that's Module 3)
- **Not adding** image support (task says Module 1 is text-only)
- **Not modifying** the `@traceable` decorator or its parameters
- **Not changing** library versions in `pyproject.toml`
- **Not validating** the API key format (check.py already does this)
- **Not creating** additional test files (existing tests cover all requirements)

## Work Units

This is one small unit of work: implementing one function body in one file, approximately 30-40 lines of code.
