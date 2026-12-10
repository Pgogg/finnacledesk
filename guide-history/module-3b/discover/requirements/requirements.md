# Module 3b Requirements: The Guard and the Agent

## Goal
Add an AI agent to FinnacleDesk that decides which tool to call, executes it, and returns an answer. Two guardrails protect against misuse and cost overruns: a guard function that refuses questions about other employees' data before any AI call, and a hard limit of 4 AI calls per message.

## Functional Requirements

### R1: Guard refuses other employees' staff IDs
The `guard.refusal_for(text, asker_id)` function checks the message text for staff IDs in the format E012 or e012 (case-insensitive). If the message names any staff ID other than the asker's own, the function returns `{"title": "...", "reason": "..."}` with a refusal message. If the message names no staff ID or only the asker's own ID, it returns `None` and the message continues to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is the status of my last claim?" and "Show me E017's claims" from E017 pass through.

### R2: Agent loops between model and tools
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with two nodes (model step and tool step) and one conditional edge. The model step calls Gemini with the conversation and available tools. If Gemini requests tools, the edge routes to the tool step, which calls each requested tool and appends the results to the conversation. The edge then routes back to the model step. If Gemini returns text or the AI call limit is reached, the edge ends the graph.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks the agent calls `get_my_expense_claims`, then returns an answer mentioning EXP-0033.

### R3: Steps recorded in order
The agent tracks each AI call and tool call in a steps list as they happen. Each AI call adds an `ai_step()` entry; each tool call adds a `tool_step()` entry. The final result includes the steps in execution order.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the steps are `["ai", "tool", "ai"]` for a one-tool conversation.

### R4: Usage metrics summed
The agent sums input_tokens, output_tokens and total_tokens across all AI calls and returns them in the result, along with the count of AI calls made.

**Test:** `test_the_tokens_are_added_up` checks that two AI calls (100 input, 20 output each) sum to (200, 40, 240).

## Guardrails (enforced in code)

### G1: Refused messages never reach the AI model
A message naming another employee's ID is refused in `guard.refusal_for()` before `agent.answer()` is called. The handler's flow ensures the guard runs first, so such messages make zero AI calls and zero tool calls.

**How enforced:** `handler.py` calls `guard.refusal_for()` first and returns a refusal immediately if one is returned. The agent is never invoked.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks "Show me E012's claims" from E017 makes 0 AI calls, with steps containing only `["refusal"]`.

### G2: Agent stops after 4 AI calls
The agent counts AI calls and stops routing to the tool step after the 4th call, even if the model continues requesting tools. This prevents runaway loops from spending money.

**How enforced:** The state tracks `ai_calls`. The routing edge checks `ai_calls < MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`) before continuing to the tool step.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops requesting tools and checks it makes at most 4 AI calls.

## Success Criteria
1. All tests in `tests/test_module3b.py` pass
2. `ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033
4. `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool calls
5. `uv run check.py` passes
