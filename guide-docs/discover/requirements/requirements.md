# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Google's Gemini API and return the answer with accurate token counts and timing. The function must handle transient failures by retrying up to 3 times with exponential backoff, ensuring the helpdesk remains reliable even when Gemini is temporarily overloaded.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model, message text as contents, and system instruction in the config.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return answer text
Extract the response text and return it in the `reply` field. If the response has no text, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks the reply contains Gemini's response text.

### FR3: Return real token counts
Read token counts from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and return them as `input_tokens`, `output_tokens`, `total_tokens` in the `usage_metadata` dict. Never estimate or invent these numbers.

**Test:** `test_it_returns_the_real_token_counts` verifies the counts match the response's usage_metadata exactly (12, 5, 17 from the fake).

### FR4: Measure total duration
Measure the time from start to finish, including all retry attempts, and return it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry on failure
If `generate_content()` raises any exception, retry the call. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` (maximum 3 attempts total) and `wait_exponential(multiplier=1, min=1, max=4)` (two waits between the 3 attempts, about 1s and 2s).

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds.

### FR6: Raise error after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API failed after 3 attempts".

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: API key security
The GEMINI_API_KEY must only be read from the `.env` file via `os.getenv()`. The key must never be printed to console, written to logs, or saved to any file.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` only. No print, logging, or file write statements include the key variable. The finish stage runs a grep check on staged files to ensure no keys are committed.

**Test:** Manual verification during code review and the key check command at Finish stage.

### G2: Preserve tracing decorator
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith receives token counts and can calculate costs accurately.

**Enforcement:** Only modify the function body; the decorator line stays exactly as given.

**Test:** Visual inspection that the `@traceable(run_type="llm", ...)` line is unchanged.

### G3: Use accurate token counts
Token counts must come directly from Gemini's `usage_metadata` in the response. Never estimate, calculate, or hardcode token counts.

**Enforcement:** Read from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count` only. No arithmetic or guessing.

**Test:** `test_it_returns_the_real_token_counts` checks the returned counts match the response exactly.

## Success Criteria

1. All tests in `tests/test_module1.py` pass (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
4. No API keys appear in any committed files
