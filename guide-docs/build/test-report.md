# Test Report - Module 1

## Unit Tests

**Command:** `uv run pytest tests/test_module1.py -v`

**Result:** ✓ PASS

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\vedan\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests\test_module1.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 4.37s =========================
```

All 6 non-live tests passed:
- `test_it_returns_the_answer` - reply field contains Gemini's response
- `test_it_returns_the_real_token_counts` - token counts match usage_metadata (12, 5, 17)
- `test_it_sends_the_question_and_the_instruction` - API call uses correct model, contents, and config
- `test_it_reports_how_long_the_call_took` - duration is a number >= 0
- `test_a_failure_is_retried` - one failure triggers second attempt that succeeds
- `test_it_gives_up_after_three_attempts` - exactly 3 attempts made before raising GeminiAPIError

Live test (`test_live_gemini_answers`) skipped as expected (requires RUN_LIVE=1).

## Extra Unit Tests

**Command:** `uv run pytest tests/test_extra_module1.py -v`

**Result:** ✓ PASS

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\vedan\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 1 item                                                               
tests\test_extra_module1.py .                                            [100%]
============================== 1 passed in 0.40s ==============================
```

Test confirms empty response returns "" as required by FR2.

## CLI Test

**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:** ✓ PASS

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help answer your HR, IT, and general workplace questions. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.94,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 1.94
  }
}
```

Real token counts received: input=44, output=37, total=81 (all > 0).

## Integration Checks

**Command:** `uv run python check.py`

**Result:** ✓ PASS - 7/7 checks passed

```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Chat Page Route Test

**Manual test:** POST /api/chat with TestClient

**Result:** ✓ PASS

- Status: 200
- Reply: Received complete response text
- Usage: `{'ai_calls': 1, 'input_tokens': 44, 'output_tokens': 42, 'total_tokens': 86, 'seconds': 1.11}`
- Steps: `[{'kind': 'ai', 'title': 'Asked Gemini', 'seconds': 1.11, 'tokens': 86}]`

Chat endpoint correctly returns reply, steps, and usage with real token counts.

## Summary

All tests pass successfully:
- 6/6 unit tests (Module 1)
- 1/1 extra test (empty response)
- CLI test with real API
- 7/7 integration checks
- Chat route test

The implementation correctly:
- Calls Gemini API with retry logic (up to 3 attempts)
- Returns reply text (or "" if empty)
- Extracts real token counts from usage_metadata
- Measures total duration including retry waits
- Converts final failures to GeminiAPIError
- Preserves @traceable decorator for LangSmith
