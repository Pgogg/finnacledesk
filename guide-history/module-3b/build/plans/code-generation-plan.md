# Module 3b Code Generation Plan

## guard.py

- [x] Import `re` for regex pattern matching
- [x] Define a compiled regex pattern for staff IDs: `[Ee]\d{3}` (matches E012, e012, etc.)
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall()` to find all staff IDs in the message text
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check each found ID: if any is not the asker's ID (case-insensitive), return refusal dict
  - [x] Return `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}`
  - [x] If no other employee IDs found, return `None`

## agent.py

- [x] Import required modules: `google.genai.types`, `mcp.ClientSession`, `langgraph.graph.StateGraph`, `langgraph.graph.END`
- [x] Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define the state TypedDict with keys: `conversation`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- [x] Define `model_step(state)` function:
  - [x] Extract conversation and tools from state
  - [x] Call `await call_model(conversation, tools)`
  - [x] Append the returned content to conversation
  - [x] Increment `ai_calls` by 1
  - [x] Add input/output/total tokens to running totals
  - [x] Extract text from result and store in `reply`
  - [x] Append `ai_step(ai_calls, result)` to steps list
  - [x] Store tool_calls in state for routing decision
  - [x] Return updated state
- [x] Define `tools_node(state)` function:
  - [x] Extract tool_calls from state
  - [x] For each tool call:
    - [x] Call `await call_tool(session, call.name, call.args, asker_id)` with timing
    - [x] Store result in tool_results as `{"name": name, "data": data}`
    - [x] Append `tool_step(name, data, seconds)` to steps list (using the imported helper)
  - [x] Build tool_reply message from all (call, result) pairs
  - [x] Append tool_reply to conversation
  - [x] Clear tool_calls from state (so routing knows they're done)
  - [x] Return updated state
- [x] Define `should_continue(state)` routing function:
  - [x] If `state.get("tool_calls")` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`: return "tools"
  - [x] Otherwise return END
- [x] In `answer(session, text, asker_id)`:
  - [x] Get available tools with `await list_tools(session)`
  - [x] Initialize state with conversation starting with user's message, empty reply, empty steps/tool_results, zero counters
  - [x] Build StateGraph: add model_step node, add tools_node node
  - [x] Set entry point to model_step
  - [x] Add conditional edge from model_step using should_continue
  - [x] Add edge from tools_node back to model_step
  - [x] Compile the graph
  - [x] Invoke the graph with initial state
  - [x] Extract and return final state values: reply, steps, ai_calls, tokens, tool_results
