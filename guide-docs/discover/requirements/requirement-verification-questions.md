# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini fails, should we retry on **all exceptions** (network errors, rate limits, server errors), or only on specific transient errors like 503 or 429?

**Options:**
- A. Retry on all exceptions from `generate_content()` (simplest, matches test behavior)
- B. Only retry on specific HTTP status codes (503, 429)
- C. Retry on all exceptions except authentication errors (401, 403)
- D. Other (please describe)

**Recommended:** A — The tests show `RuntimeError` being retried, and in a real service desk it's safer to retry most failures since Gemini might be temporarily unavailable. We'll still give up after 3 attempts.

**Why:** The fake test client raises `RuntimeError("503 The model is overloaded")` and expects it to be retried. In production, various transient issues (network, overload, timeouts) can occur, and retrying is the right behavior for all of them.

[Answer]: A

---

## Question 2: Response text handling
If Gemini's response has no text (empty or None), should we return an empty string `""` or raise an error?

**Options:**
- A. Return empty string `""` (the docstring says this)
- B. Raise GeminiAPIError("No response text")
- C. Return a default message like "No response available"
- D. Other (please describe)

**Recommended:** A — The docstring explicitly says `reply: the answer's text ("" if there is none)`, so return an empty string.

**Why:** The docstring is clear, and the handler already deals with the response appropriately.

[Answer]: A

---

## Question 3: Duration measurement scope
Should `duration` include only the successful call's time, or the total time including all retry attempts?

**Options:**
- A. Total time including all retries (more useful for monitoring)
- B. Only the final successful call
- C. Other (please describe)

**Recommended:** A — The docstring says "the seconds the call took, including any retries", which is more useful for understanding the real user experience and cost.

**Why:** The docstring explicitly states "including any retries", and this gives a true picture of how long the user waited.

[Answer]: A

---

## Question 4: GeminiAPIError message content
When all 3 attempts fail, what should the error message say?

**Options:**
- A. Generic: "Gemini API failed after 3 attempts"
- B. Include the last exception's message: "Gemini API failed after 3 attempts: {last_error}"
- C. Keep it very short: "AI service unavailable"
- D. Other (please describe)

**Recommended:** A — Short and clear, since handler.py converts it to a friendly user message anyway. We don't need to expose technical details.

**Why:** The handler catches `GeminiAPIError` and shows a friendly message to users. The error message is for logging, not end users, but keeping it simple is best.

[Answer]: A

---

## Question 5: Tenacity decorator usage
Should we use tenacity's `@retry` decorator, or manually implement retry logic in a loop?

**Options:**
- A. Use `@retry` decorator (cleaner, matches the task description)
- B. Manual loop with try-except (more explicit control)
- C. Other (please describe)

**Recommended:** A — The task explicitly mentions "tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`", which suggests using the decorator.

**Why:** The task description specifically names tenacity's features, the library is already imported, and the decorator is cleaner than manual retry logic.

[Answer]: A

---

## Assumptions

1. **API key validation**: We assume the GEMINI_API_KEY is valid; we won't check for empty keys since `check.py` already validates this.

2. **Model name**: We use `MODEL_NAME` constant as-is ("gemini-3.5-flash-lite"); we don't validate if it exists.

3. **System instruction format**: We pass `system_instruction` as a string directly to `GenerateContentConfig`; Gemini's SDK handles the format.

4. **Token count presence**: We assume `usage_metadata` with the three token count fields is always present in successful responses.

5. **Timing precision**: We'll use `time.time()` for duration measurement (seconds as float), which gives sufficient precision.

6. **Config object**: We create a new `GenerateContentConfig` for each call rather than reusing it.
