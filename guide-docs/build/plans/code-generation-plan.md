# Code Generation Plan: Module 1

## Steps to Implement `call_gemini()`

### Step 1: Create the retry-enabled helper function
- [x] Define a nested function `_make_call()` inside `call_gemini()` that takes no parameters
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Make the API call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why this approach:** Tenacity's `@retry` decorator needs to wrap a function. By putting the API call in a helper, the retry logic is automatic and clean. If any exception is raised, tenacity will retry up to 3 times total with exponential backoff.

### Step 2: Add timing and error handling to the main function
- [x] Record the start time: `start_time = time.time()`
- [x] Wrap the helper call in a try-except block
- [x] In the try block, call `response = _make_call()`
- [x] In the except block (catching all exceptions), raise `GeminiAPIError("Failed to connect after 3 attempts")`

**Why:** The timing needs to surround everything including retries. The try-except catches when all 3 retries fail and raises the user-friendly error.

### Step 3: Extract the response data
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Get the usage metadata: `usage = response.usage_metadata`
- [x] Extract token counts into a dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** We handle the edge case where response might not have text (return empty string). Token counts are read directly from the response's usage_metadata attributes and mapped to the dict keys the handler expects.

### Step 4: Calculate duration and return the result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the result dict with three keys: `reply`, `usage_metadata`, `duration`

**Why:** Duration is wall-clock time (includes retry waits). The return dict matches what the handler and tests expect.

### Step 5: Verify the implementation
- [x] Check that the `@traceable` line above `call_gemini()` is unchanged
- [x] Check that all imports are already present (no new imports needed)
- [x] Check that the function signature and docstring are unchanged
- [x] Read through the code to ensure it matches all 6 functional requirements

**Why:** Final verification before running tests ensures we haven't accidentally changed the given parts.

## Expected Code Structure

```python
@traceable(...)  # unchanged
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # docstring unchanged
    
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_call():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(...)
        return response
    
    try:
        response = _make_call()
    except Exception:
        raise GeminiAPIError("Failed to connect after 3 attempts")
    
    # Extract data from response
    reply = ...
    usage_metadata = {...}
    duration = time.time() - start_time
    
    return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
```

## Verification After Writing Code

After implementing all steps, I will:
1. Run `uv run pytest tests/test_module1.py` and verify all tests pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with token counts > 0
3. Run `uv run check.py` and verify all 7 checks pass
4. Write a test report quoting the real output from each command
