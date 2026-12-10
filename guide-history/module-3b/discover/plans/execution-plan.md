# Module 3b Execution Plan

## Files to Change

### 1. `guard.py` - Add staff ID pattern matching
**What:** Implement `refusal_for(text, asker_id)` to detect staff IDs in the message text using a case-insensitive regex pattern (E012, e012, etc.). If a staff ID other than the asker's is found, return a refusal dict; otherwise return None.

**Why first:** The guard must work before the agent is built, so refused messages can be tested independently.

**Lines of code:** ~15 lines (import re, compile pattern, search text, compare IDs, return refusal or None)

### 2. `agent.py` - Build the LangGraph agent
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph with:
- State: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (int), tool_results (list)
- Model node: calls `call_model()`, appends the Content to conversation, updates tokens and ai_calls, appends ai_step
- Tool node: calls each requested tool with `call_tool()`, appends tool_reply() to conversation, appends tool_step for each
- Edge: routes to tool node if tools requested AND ai_calls < MAX_AI_CALLS, else END

**Why second:** The agent depends on understanding the full conversation flow from start to finish.

**Lines of code:** ~80-100 lines (state dict, two node functions, routing function, graph setup and invocation)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3b.py` - all 7 tests must pass
2. **Manual ask.py tests:**
   - `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
   - `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
   - `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
3. **Code quality:** `uv run check.py` - all checks must pass

## What We Will Not Do

- No conversation memory across messages (full build only)
- No allow-list of permitted questions (full build only)
- No asking clarifying questions back to the user (full build only)
- No streaming responses (not in scope)
- No retry logic beyond what `call_model()` already has (already handled)
- No custom error messages for different refusal types (one refusal message is sufficient)
