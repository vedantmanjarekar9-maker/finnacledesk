# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create inner helper function with retry decorator
- [x] Define a small inner function `_call_api()` inside `call_gemini()` that takes client, config, model, and message
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)` decorator to this helper
- [x] The helper only calls `client.models.generate_content()` and returns the response
- [x] With `reraise=True`, after 3 failures tenacity raises the original exception (not RetryError)

**Why a helper:** Separating the retried API call from timing and result processing keeps timing measurement outside the retry loop, so `duration` includes all retry waits. The `reraise=True` parameter ensures we get the real exception (like RuntimeError or network errors), not a tenacity wrapper.

### Step 2: Set up timing measurement in call_gemini()
- [x] At the start of `call_gemini()` body, capture start time: `start_time = time.time()`
- [x] This is outside the helper, so it captures the full duration including all retry waits

**Why outside helper:** Timing must cover the entire operation including exponential backoff waits between retries, giving us the true user experience time.

### Step 3: Create Gemini client and config in call_gemini()
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] These are created once, before calling the helper

**Why in outer function:** Client and config don't change between retries, so we create them once in the outer function.

### Step 4: Call the retrying helper and handle failures
- [x] Wrap the helper call in try-except
- [x] In try block: `response = _call_api(client, config, MODEL_NAME, message_text)`
- [x] In except block: catch any Exception and raise `GeminiAPIError("Gemini API failed after 3 attempts")` from e
- [x] This converts the real exception (after 3 attempts) into our custom error type

**Why try-except here:** After tenacity exhausts retries and re-raises the original exception, we catch it and convert to GeminiAPIError so handler.py recognizes it as an AI failure.

### Step 5: Extract response text
- [x] Get text from response: `reply = response.text if hasattr(response, "text") and response.text else ""`
- [x] Handle case where response has no text by returning empty string

**Why defensive:** Some responses might not have text, or text might be None. We return "" as specified in the docstring and FR2.

### Step 6: Extract token counts from usage_metadata
- [x] Read prompt tokens: `input_tokens = response.usage_metadata.prompt_token_count`
- [x] Read candidate tokens: `output_tokens = response.usage_metadata.candidates_token_count`
- [x] Read total tokens: `total_tokens = response.usage_metadata.total_token_count`
- [x] Build usage dict: `usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why exact mapping:** LangSmith needs these exact field names and values for cost calculation. We never estimate or calculate these ourselves.

### Step 7: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return dict: `return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why at the end:** Duration captures the entire call including retries and waits, then we return all required fields.

### Step 8: Verify implementation
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Check the `@traceable` decorator line is unchanged (stays above call_gemini, no decorators added to it)
- [x] Confirm no API key is printed or logged
- [x] Verify all token counts come from response.usage_metadata

**Why final check:** Ensures we meet all guardrails before running tests.

## Code Structure

```python
@traceable(...)  # unchanged, stays as given
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # docstring unchanged
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
    def _call_api(client, config, model, contents):
        """Inner helper that retries the API call. With reraise=True, final failure raises the real exception."""
        return client.models.generate_content(model=model, contents=contents, config=config)
    
    start_time = time.time()
    
    try:
        # Create client and config
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        
        # Call API with retry
        response = _call_api(client, config, MODEL_NAME, message_text)
        
        # Extract reply
        reply = response.text if hasattr(response, "text") and response.text else ""
        
        # Extract tokens
        usage_metadata = {
            "input_tokens": response.usage_metadata.prompt_token_count,
            "output_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count
        }
        
        # Calculate duration and return
        duration = time.time() - start_time
        return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
        
    except Exception as e:
        raise GeminiAPIError("Gemini API failed after 3 attempts") from e
```

## Estimated Size
Approximately 30-35 lines of code (function body including inner helper, excluding the existing @traceable decorator and docstring).
