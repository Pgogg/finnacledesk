# Requirements: Module 1 - The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini AI and receive answers with accurate token usage for cost tracking.

## Functional Requirements

### FR1: Send Question to Gemini
The function must call the Gemini API using:
- Client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Method: `client.models.generate_content()`
- Parameters: `model=MODEL_NAME`, `contents=message_text`, `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, message text, and system instruction are passed.

### FR2: Return Gemini's Reply
Extract the response text and return it in a dict with key `reply`. If Gemini returns no text or an empty string, return `""` as the reply value.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's response text.

### FR3: Report Real Token Counts
Read the token counts from the response's `usage_metadata` attributes:
- `prompt_token_count` → dict key `input_tokens`
- `candidates_token_count` → dict key `output_tokens`
- `total_token_count` → dict key `total_tokens`

Never estimate or invent these numbers. LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned dict has `usage_metadata` with all three counts matching the response.

### FR4: Measure Call Duration
Record the total wall-clock time (in seconds) from start to finish, including all retry waits and API calls. Return it in the dict with key `duration`.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry on Failure
If the API call raises any exception, retry the call. Allow up to 3 attempts total, with exponential backoff wait times that grow from 1 second (minimum) to 4 seconds (maximum), using multiplier=1. Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies that one failure is followed by a successful retry (2 calls total).

### FR6: Raise Error After All Retries Fail
If all 3 attempts fail, raise `GeminiAPIError` with a short, user-friendly message (e.g., "Failed to connect after 3 attempts"). The handler will turn this into a polite reply for the employee.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 calls are made before raising `GeminiAPIError`.

## Guardrails

### G1: Protect the API Key
The API key must stay in `.env` and never be printed, logged, or written to any file. The function reads it only via `os.getenv("GEMINI_API_KEY")`, which is already set up by `load_dotenv()` at the module's top.

**Test:** Manual check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: Preserve LangSmith Tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call to LangSmith with the model name, tokens, and cost. The decorator reads the `usage_metadata` dict from the return value.

**Test:** Visual inspection that the `@traceable` line is unchanged, and `uv run check.py` passes (which calls the live API and verifies the full integration).

### G3: No Changes to Given Files
Only `gemini_client.py` may be modified (the body of `call_gemini()` only). The files `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` must not be changed.

**Test:** Visual inspection and git diff showing only `gemini_client.py` changed.

## Testing Strategy

- **Unit tests:** Run `uv run pytest tests/test_module1.py`. All tests pass except the `@pytest.mark.live` test, which is skipped unless `RUN_LIVE=1` is set.
- **Integration test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with real token counts > 0.
- **Full check:** Run `uv run check.py` to verify all endpoints, the Gemini API, LangSmith tracing, and the handler work end-to-end.
