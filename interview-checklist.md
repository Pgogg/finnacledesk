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
   The desk has four main parts: the chat page (served by `main.py` with FastAPI), the handler (`handler.py` with the `handle()` function that processes each message), the MCP server (`finnacle_mcp_server/server.py` with tools like `search_handbook` and `get_my_expense_claims`), and the Gemini client (`gemini_client.py` with retry logic). Each message flows from the web page through the handler, which searches the handbook and calls Gemini, then back as HTML. I separated the MCP server into its own process because tools need to run in isolation—if a tool crashes or hangs, it doesn't take down the desk. Module 3a added the claims tool to the MCP server; Module 3b (not yet built) will add the agent that decides when to call these tools.

2. **How do you know the AI's answer is right?**
   I built `found_rule_ids()` in `handbook_search.py` that filters citations to only rule IDs the search actually found, preventing hallucinations. When I tested with "What does rule FIN-099 say?", Gemini mentioned FIN-099 in its reply but my function returned an empty list because FIN-099 wasn't in the search results, so zero citations appeared. The desk searches the handbook with embeddings (cosine similarity), gives the top 5 passages to Gemini as context, and shows only verified sources—the finance team can check every answer against the real handbook rules.

3. **What is the agent not allowed to do, and how is that enforced?**
   I built `get_my_expense_claims` in `finnacle_mcp_server/server.py` with zero input parameters beyond Context, so the AI model has no way to specify an employee ID in the tool call. The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr()`, which comes from the desk's trusted system context (set by `mcp_runtime.py`), never from the model's output. When I tested with `tools_check.py --as E017`, the tool returned only claim EXP-0033; E017 cannot see E012's claims no matter how the AI model phrases the request, because the employee filter happens server-side with the system-provided asker_id.

4. **What happens when the model's API fails or limits you?**
   I built `call_gemini()` in `gemini_client.py` with tenacity's retry decorator that attempts up to 3 times total with exponential backoff (wait times from 1 to 4 seconds). When I tested it, the function correctly retried 3 times when receiving 401 errors, then raised `GeminiAPIError` which the handler turned into "I apologize, but I'm having trouble connecting right now. Please try again in a moment." This ensures employees always get a polite response even when Gemini is overloaded or unreachable.

5. **What data goes to the model, and should it?**
   All the data in FinnacleDesk is synthetic—fake employees, fake claims, fake rules—so nothing real goes to Gemini. My API keys stay in `.env` (which is in `.gitignore`) and are loaded with `python-dotenv` in both `gemini_client.py` and the MCP server. The critical privacy rule is in Module 3a: the `asker_id` comes from `ctx.request_context.meta` (system context set by `mcp_runtime.py`), never from the user's message text, so the AI model cannot trick the system into revealing another employee's data by asking "Show me claims for E012."

6. **Which data structure or algorithm does your system rely on, and why?**
   The handbook search in Module 2 uses vectors (768-dimensional embeddings from Gemini) compared by cosine similarity, with ChromaDB returning the top-k (k=5) closest passages. This finds rules by meaning, not exact word matches—"What is my meal limit?" correctly retrieves FIN-001 even though the question doesn't say "reimbursement" or "grade." My `found_rule_ids()` function uses a set of rule IDs for O(1) membership checking, so filtering FIN-099 out of a reply takes the same time whether there are 12 rules or 1,200.

7. **What does one answer cost, and how slow is it?**
   In my test with `ask.py` asking "What is FinnacleDesk?", Gemini returned a response in 1.77 seconds using 96 total tokens (44 input + 52 output). The `call_gemini()` function extracts real token counts from `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) which LangSmith uses to calculate the actual cost per call. Module 3a only built the tool; it doesn't yet call Gemini because Module 3b (the agent) isn't built. When Module 3b is complete, each claims question will need 2-3 AI calls: one to decide whether to use the tool, one to call it, and one to format the results into a helpful reply.

8. **What did you build, and how did you work?**
   I built Modules 1, 2, and 3a following the G.U.I.D.E. classroom workflow with Kiro as my AI pair programmer. Each module is tagged in git: `module-1` (the desk with Gemini and retries), `module-2` (handbook search and citation verification), `module-3a` (the claims tool). The workflow documents every decision in `guide-docs/`: requirements, execution plans, code generation plans, and a complete audit trail with timestamps. In Module 3a, Kiro's checklist said to use a Pydantic model with no fields to enforce zero inputs, but I chose answer B in the questions file (Context parameter only, no Pydantic model at all) because it's simpler and the tests verify the input schema has no properties.
