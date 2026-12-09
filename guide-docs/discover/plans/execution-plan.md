# Execution Plan: Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**Why:** This is the single deliverable for Module 1. The function signature, imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator are already in place and must stay unchanged.

**What stays the same:**
- All imports at the top
- The `MODEL_NAME = "gemini-3.5-flash-lite"` constant
- The `GeminiAPIError` exception class
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**What gets written:**
- The function body that:
  1. Records the start time
  2. Creates a Gemini client with the API key from environment
  3. Makes the API call with retry logic (up to 3 attempts, exponential backoff)
  4. Extracts the reply text and token counts from the response
  5. Calculates the duration
  6. Returns a dict with `reply`, `usage_metadata`, and `duration`

## Tests to Run

### Unit Tests
- `uv run pytest tests/test_module1.py` - All tests must pass (the `@pytest.mark.live` test will be skipped)

### Integration Tests
- `uv run ask.py "What is FinnacleDesk?" --as E012` - Must print a reply with real token counts > 0

### Full System Check
- `uv run check.py` - All 7 checks must pass

## What We Will NOT Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain untouched
- **No new dependencies:** All required libraries (`google-genai`, `tenacity`, `langsmith`, `python-dotenv`) are already in `pyproject.toml`
- **No logging in `call_gemini()`:** Per your answer to Question 4, let the handler level manage logging
- **No extra test files:** The existing tests are sufficient (you chose not to add your own)
- **No configuration changes:** The `.env` file, `MODEL_NAME`, and `@traceable` decorator stay as-is

## Implementation Approach

The retry logic will use a helper function decorated with tenacity's `@retry`. This separates concerns:
- The outer `call_gemini()` manages timing and return value formatting
- The inner helper handles the actual API call with automatic retries

This keeps the code clean and makes the retry behavior explicit.
