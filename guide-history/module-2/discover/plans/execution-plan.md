# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook text and extracts each rule as a separate passage. Uses the given `RULE_ID_PATTERN` regex to find rule headings, then extracts the text between consecutive headings.

**Why this order:** This must work first because `build_index.py` needs it to create the index that `search()` will query.

### 2. `handbook_search.py` 
**Functions to implement:**
- `search(question: str) -> List[dict]`
- `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What they do:** 
- `search()` converts the question to a vector, queries Chroma for the TOP_K closest passages, and returns them with scores calculated as `1 - cosine_distance`.
- `found_rule_ids()` extracts rule IDs from the reply text, filters them against the passages that the search actually found, and returns them in order of first mention.

**Why this order:** `search()` before `found_rule_ids()` because the tests naturally flow that way, and the handler uses them in this sequence.

## Tests to Write

No new test files needed. All tests already exist in `tests/test_module2.py` and are locked. The existing tests cover:
- Handbook splitting (12 rules, correct boundaries, all fields present)
- Search ordering and scoring (best-first, scores 0-1)
- Rule ID filtering (only found IDs kept, made-up IDs rejected)

## What We Will NOT Do

1. **Not changing given code:** The download, cleaning, embedding and storing in `build_index.py` stay as-is. Same for `open_collection()` and `embed_question()` in `handbook_search.py`, all of `handler.py`, `main.py`, and `ui/`.

2. **Not adding new dependencies:** Chromadb is pinned at 1.5.9. All needed libraries are already installed.

3. **Not building extras:** No new test files, no optimizations, no caching, no alternative search methods. Only the three required functions.

4. **Not changing test file:** `tests/test_module2.py` is locked and must pass as-is.

## Work Units

**Unit 1: Parse and index the handbook**
- Implement `split_into_rules()` in `build_index.py`
- Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
- Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`
- Run `uv run build_index.py` and verify "Rules indexed: 12"

**Unit 2: Search and filter**
- Implement `search()` in `handbook_search.py`
- Implement `found_rule_ids()` in `handbook_search.py`
- Run all tests in `tests/test_module2.py`
- Run `uv run ask.py` with test questions
- Run `uv run check.py`
