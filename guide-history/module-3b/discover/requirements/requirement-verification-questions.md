# Requirement Verification Questions for Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names another employee's staff ID, which pattern should the guard use?

A. Match only uppercase format: E012, E013, etc.
B. Match case-insensitive format: E012, e012, E013, e013, etc. (Recommended)
C. Match any E followed by digits: E1, E12, E012, E0012, etc.
D. Other (please describe)

**Why B is recommended:** The task says "people may type them in lower case too (e012)", and test cases check both E012 and e012. Case-insensitive matching handles both.

[Answer]: B. Match case-insensitive format: E012, e012, E013, e013, etc. (Recommended)

---

## Question 2: LangGraph state structure
What should the agent's state contain to track the conversation and results?

A. Only the conversation (list of Content objects) and final reply text
B. Conversation, reply, steps list, usage counters, and tool results (Recommended)
C. Just the reply text and tool results
D. Other (please describe)

**Why B is recommended:** The return value must include reply, steps, ai_calls, tokens, and tool_results. The state needs to build all of these as the graph runs.

[Answer]: B. Conversation, reply, steps list, usage counters, and tool results (Recommended)

---

## Question 3: Edge routing logic
After a model step, when should the agent continue to the tool step?

A. Continue only if the model asked for tools
B. Continue if the model asked for tools AND fewer than MAX_AI_CALLS have been made (Recommended)
C. Continue if the model asked for tools OR the reply is empty
D. Other (please describe)

**Why B is recommended:** The guardrail requires stopping after 4 AI calls, so the edge must check both conditions: tools requested and limit not reached.

[Answer]: B. Continue if the model asked for tools AND fewer than MAX_AI_CALLS have been made (Recommended)

---

## Question 4: Multiple tool calls in one turn
If the model asks for multiple tools in a single AI response, how should the tool step handle them?

A. Call only the first tool
B. Call all requested tools in sequence (Recommended)
C. Reject the response and end
D. Other (please describe)

**Why B is recommended:** Models can request multiple tools at once. Each should be called, and all results returned together in a single tool_reply() message.

[Answer]: B.. Call all requested tools in sequence (Recommended)

---

## Question 5: Final reply when hitting the limit
If the agent stops after 4 AI calls without a text answer, what should it return?

A. Return an empty string for the reply (Recommended)
B. Return "I couldn't complete this request"
C. Return the last tool result as text
D. Other (please describe)

**Why A is recommended:** The task says `reply: the model's final text ("" if it stopped at the limit without one)`. An empty string signals the limit was hit.

[Answer]: A. Return an empty string for the reply (Recommended)

---

## Assumptions
1. The staff ID format is exactly one letter E followed by three digits (E012, E017, etc.), based on the examples and test data.
2. The guard checks the entire message text for any staff ID pattern, not just the beginning.
3. The LangGraph should use StateGraph from langgraph.graph.
4. Tool calls are made sequentially in the order the model requested them.
5. Each step (ai_step and tool_step) is appended to the steps list as it completes.
