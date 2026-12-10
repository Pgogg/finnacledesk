# Requirements: Module 2 - RAG over the Handbook

## Goal
Make the desk answer Finance questions from the company handbook instead of Gemini's memory. The desk searches the handbook for the closest rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This lets the finance team verify every answer against the real handbook.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into 12 individual rules, each extracted from text that matches the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`). Each rule contains:
- `rule_id`: the ID (FIN-001, AUTO-001, etc.)
- `title`: the rule's name (Meals, Submission deadline, etc.)
- `text`: the rule's content from the end of its heading to the start of the next heading, with markdown preserved as-is
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass.

### FR2: Find the closest rules by meaning
Given a question, the search returns the TOP_K (5) handbook passages closest by meaning, using embeddings and cosine similarity. Each passage includes all metadata (rule_id, title, text, source) plus a `score` from 0 to 1, where the score is `1 - cosine_distance` clamped to [0, 1]. Results are ordered best-first.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass. The search uses `embed_question()` to convert the question to a vector and `open_collection()` to access the Chroma index.

### FR3: Show only verified rule IDs as sources
The desk shows as citations only the rule IDs that (a) the reply mentions AND (b) the search actually found. Rule IDs are matched case-sensitively with word boundaries. If the reply mentions the same ID multiple times, it appears only once in the citation list, at its first position. A made-up ID such as FIN-099 never appears as a source.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass. The function is plain Python with no AI call.

## Guardrails

### G1: No hallucinated sources
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it in the reply. The `found_rule_ids()` function filters the reply's IDs against the search results.

**Enforcement:** `found_rule_ids()` only returns IDs present in the `passages` list. Test: asking about FIN-099 (which doesn't exist) produces zero citations.

### G2: Rule text boundaries are correct
A rule's text must stop exactly at the next rule's heading, so no rule swallows the next one. This keeps the passages accurate and prevents embedding irrelevant content.

**Enforcement:** `split_into_rules()` uses regex to find each heading's position and extracts text only between consecutive headings. Test: FIN-001's text contains "2,500" but not "FIN-003".

### G3: Embedding format matches indexing format
The question embedding must use task type `RETRIEVAL_QUERY` while the passages used `RETRIEVAL_DOCUMENT`. This ensures the embeddings are optimized for search.

**Enforcement:** `embed_question()` (given) uses `RETRIEVAL_QUERY`. We use it as-is. Test: `test_the_closest_rule_comes_first()` finds the right passage.

### G4: Clear error when index is missing
If the handbook index hasn't been built, `search()` must raise a clear error telling the user to run `build_index.py`. The error must not be hidden or converted to an empty result.

**Enforcement:** `open_collection()` (given) raises `FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")`. The `search()` function lets this error propagate without catching it. Test: handler.py catches the error and continues without passages (already implemented).

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Split handbook | Unit test checks 12 rules extracted, each with correct fields and boundaries |
| FR2: Closest passages | Unit test with fake embedder checks ordering, scores, and all fields present |
| FR3: Verified IDs only | Unit test checks filtering and ordering; integration test checks end-to-end with handler |
| G1: No hallucinations | Integration test asks about FIN-099, verifies zero citations |
| G2: Text boundaries | Unit test checks FIN-001 doesn't contain FIN-003 |
| G3: Embedding format | Given code uses correct task types; search test verifies it works |
| G4: Clear error on missing index | `open_collection()` raises clear error; `search()` propagates it |

Success is confirmed when all tests in `test_module2.py` pass, `build_index.py` reports 12 rules indexed, and `ask.py` correctly cites only real rules while rejecting made-up ones.
