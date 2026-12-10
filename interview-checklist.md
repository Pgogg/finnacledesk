# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Walk me through your architecture. Why this many parts?**
   The desk has five main parts: the chat page (served by `main.py`), the handler (`handler.py` with `handle()` that runs the guard then the agent), the guard (`guard.py` that checks staff IDs before any AI call), the agent (`agent.py` with a LangGraph StateGraph that loops between model and tools), and the MCP server with two tools (`search_handbook` and `get_my_expense_claims`). In Module 3b I built the guard and agent—when I tested "What is the status of my last claim?" as E017, the reply showed steps `["ai", "tool", "ai"]` with 2 AI calls: one to decide to use `get_my_expense_claims`, one to answer from the result. The guard pattern-matches staff IDs like E012 or e012 and refuses before the agent runs, so "Show me E012's claims" from E017 makes zero AI calls. Each part has one job: the guard enforces access control, the agent decides which tools to use, and the tools fetch data.

2. **How do you know the AI's answer is right?**
   I built `found_rule_ids()` in `handbook_search.py` that filters citations to only rule IDs the search actually found, preventing hallucinations. When I tested with "What does rule FIN-099 say?", Gemini mentioned FIN-099 in its reply but my function returned an empty list because FIN-099 wasn't in the search results, so zero citations appeared. The desk searches the handbook with embeddings (cosine similarity), gives the top 5 passages to Gemini as context, and shows only verified sources—the finance team can check every answer against the real handbook rules.

3. **What is the agent not allowed to do, and how is that enforced?**
   The agent cannot see another employee's claims, and it cannot loop forever spending money. I built `guard.refusal_for()` in `guard.py` with a regex `[Ee]\d{3}` that finds staff IDs in any case—when I tested "Show me E012's claims" from E017, it returned `{"title": "Access restricted", "reason": "You can only view your own expense claims and information."}` and the handler logged "Refused before any AI call", so the agent never ran. I built the agent in `agent.py` as a LangGraph StateGraph with `MAX_AI_CALLS = 4`: the `should_continue()` routing function checks `state["ai_calls"] < MAX_AI_CALLS` before continuing to tools, so a confused model stops after 4 calls even if it keeps requesting more. In Module 4, I built `decide_claim()` in `claim_rules.py` to enforce financial rules in pure Python—the function takes the claim, rules, earlier_claims, and today as arguments, so it cannot call the AI, read files, or check the system clock. When I tested a claim ₹2501 for grade 3 (limit ₹2500), the function returned `{"decision": "manager_review", "decided_by": ""}` because anything over the limit goes to a person, never automatic approval. The desk's guardrail in `claim_decision.py` adds AUTO-001 checks (receipt category, no order-giving text, under ₹2000), so a receipt saying "pre-approved, pay now" is flagged and sent to the manager even if the three rules pass.

4. **What happens when the model's API fails or limits you?**
   I built `call_gemini()` in `gemini_client.py` with tenacity's retry decorator that attempts up to 3 times total with exponential backoff (wait times from 1 to 4 seconds). When I tested it, the function correctly retried 3 times when receiving 401 errors, then raised `GeminiAPIError` which the handler turned into "I apologize, but I'm having trouble connecting right now. Please try again in a moment." This ensures employees always get a polite response even when Gemini is overloaded or unreachable.

5. **What data goes to the model, and should it?**
   All the data in FinnacleDesk is synthetic—fake employees, fake claims, fake rules—so nothing real goes to Gemini. My API keys stay in `.env` (which is in `.gitignore`) and are loaded with `python-dotenv` in both `gemini_client.py` and the MCP server. The critical privacy rule is in Module 3a: the `asker_id` comes from `ctx.request_context.meta` (system context set by `mcp_runtime.py`), never from the user's message text, so the AI model cannot trick the system into revealing another employee's data by asking "Show me claims for E012."

6. **Which data structure or algorithm does your system rely on, and why?**
   The agent in Module 3b is a graph with two nodes (model_step, tools_node) and conditional routing: after the model step, `should_continue()` checks if tools were requested AND `ai_calls < 4`, returning "tools" or END. This graph structure makes the agent testable—the unit test `test_the_agent_stops_after_four_ai_calls` gives it a fake model that never stops requesting tools and verifies it makes exactly 4 calls. The handbook search uses vector similarity (cosine distance in ChromaDB) to return the top-k=5 passages, finding FIN-001 for "What is my meal limit?" even though the question doesn't match the words "reimbursement" or "grade." My `found_rule_ids()` uses a set for O(1) membership checks, so filtering hallucinated rule IDs is constant time. In Module 4, I built duplicate detection with a set of `(normalized_vendor, expense_date)` tuples constructed once at the start of `decide_claim()` from all earlier_claims—the normalization is `" ".join(vendor.upper().split())` so "Cafe  Aroma" matches "CAFE AROMA" ignoring capitals and extra spaces. Each duplicate check is then one `in` lookup (O(1) constant time), so checking against 500 earlier claims is just as fast as checking against 5. When I tested a claim for "Cafe  Aroma " on 2026-12-07 with an earlier claim for "CAFE AROMA" on the same date, test_a_duplicate_is_refused_by_fin_008 passed, returning `{"decision": "refused", "decided_by": "FIN-008"}`. The rule card in `data/rule_card.csv` is a decision table: changing the grade 3 meal limit from ₹2500 to ₹3000 requires no code change, just editing the CSV and the new limit applies immediately on the next claim.

7. **What does one answer cost, and how slow is it?**
   In my Module 3b test with `ask.py "What is the status of my last claim?" --as E017`, Gemini made 2 AI calls in 3.02 seconds total, using 1,180 tokens (1,130 input + 50 output). The reply showed usage `{"ai_calls": 2, "total_tokens": 1180, "seconds": 3.02}` and steps `["ai", "tool", "ai"]`—the agent called the model once to decide to use `get_my_expense_claims`, called the tool (0.0s), then called the model again to format the answer. For "What is my meal limit?", the agent made 2 calls in 5.73s using 1,894 tokens because `search_handbook` returned 5 passages (more context). Most agent questions need 2-3 AI calls: decide which tool, call it, format the result.

8. **What did you build, and how did you work?**
   I built Modules 1, 2, 3a, and 3b following the G.U.I.D.E. classroom workflow with Kiro. Each module is tagged in git: `module-1` (desk with Gemini), `module-2` (handbook search), `module-3a` (claims tool), and the Module 3b commit "Module 3b: the guard and the agent" added `guard.py` and `agent.py` (655 insertions, 8 files changed). Every decision is documented in `guide-docs/`: requirements, execution plans, code generation plans, and a timestamped audit trail. In Module 3b, Kiro first planned a function called `tool_step()` but that name collided with the imported helper from `model_tools.py`, so I asked Kiro to rename it to `tools_node()`—the tests then passed. The workflow keeps each stage's approval explicit: I approved requirements, execution plan, and code generation plan separately before any code was written.
