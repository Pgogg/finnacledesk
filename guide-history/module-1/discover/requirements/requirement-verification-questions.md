# Requirements Verification Questions

## Question 1: What should happen if Gemini returns an empty response (no text)?

The tests show that the response object has a `text` attribute, but Gemini could return an empty string or no text at all in some edge cases.

**Options:**
A. Return an empty string `""` as the reply (current test expectation)  
B. Raise `GeminiAPIError` and treat it as a failure  
C. Return a default message like "No response received"  
D. Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, so return empty string.

[Answer]: A. Return an empty string `""` as the reply (current test expectation)

---

## Question 2: Should the duration include retry wait times, or only the actual API call time?

When Gemini is busy and we retry with exponential backoff, the total time includes both API calls and the wait between attempts.

**Options:**
A. Include everything: API calls + wait times between retries (total wall-clock time)  
B. Only count the actual API call durations, exclude wait times  
C. Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries", so include everything.

[Answer]: A. Return an empty string `""` as the reply (current test expectation)

---

## Question 3: What exceptions should trigger a retry?

The test shows `RuntimeError("503 The model is overloaded")`, but Gemini might raise different exceptions.

**Options:**
A. Retry on any exception (safest, matches test)  
B. Only retry on specific HTTP 5xx errors (503, 429, etc.)  
C. Only retry on specific Gemini SDK exceptions  
D. Other (please describe)

**Recommended:** A - The test uses a generic RuntimeError, suggesting we should retry broadly. This is safest for a service desk.

[Answer]: A. Retry on any exception (safest, matches test)

---

## Question 4: Should we log retry attempts for debugging?

Knowing when retries happen can help diagnose issues, but adds log noise.

**Options:**
A. Log each retry attempt with the exception message  
B. Only log the final failure after all retries exhausted  
C. No logging, let the existing logger handle it at the handler level  
D. Other (please describe)

**Recommended:** A - Helps with debugging, especially when learning. The module already has logging configured.

[Answer]: C. No logging, let the existing logger handle it at the handler level

---

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **API Key Security:** The key is already in `.env` and loaded by `load_dotenv()` at the top of the module. We just call `os.getenv("GEMINI_API_KEY")`.

2. **Retry Strategy:** Use tenacity's decorators as suggested: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` on a helper function that makes the actual call.

3. **Token Count Names:** The response's `usage_metadata` has attributes `prompt_token_count`, `candidates_token_count`, and `total_token_count`. We'll map these to the dict keys `input_tokens`, `output_tokens`, and `total_tokens`.

4. **Error Message:** When all retries fail, raise `GeminiAPIError` with a short, non-technical message suitable for the handler to show employees (e.g., "Failed to connect after 3 attempts").

5. **Timing Measurement:** Use Python's `time.time()` to record start and end times around the entire operation.

6. **Thread Safety:** Not needed - each request gets its own call, and there's no shared state to protect.

Please confirm these assumptions are correct, or let me know what needs to change.
