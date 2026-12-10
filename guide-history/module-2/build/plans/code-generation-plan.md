# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Extract text from end of current heading to start of next heading (or end of text)
- [x] Strip whitespace from the extracted text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

**Why this approach:** The regex gives us exact positions of headings, so we can slice between them. This ensures rule text stops at the next heading, not before or after.

## Step 2: Test split_into_rules()
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify both pass

## Step 3: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection (let errors propagate)
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results: ids, distances, metadatas from the query result
- [x] For each result, build a dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1 - distance))` for each passage
- [x] Add score to each passage dict
- [x] Return the list of passages (already ordered best-first by Chroma)

**Why this approach:** Chroma's query() returns results ordered by distance (closest first). We just need to convert distance to score and add all metadata fields.

## Step 4: Implement found_rule_ids() in handbook_search.py
- [x] Create a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.finditer(reply)` to find all rule ID mentions in order
- [x] For each match, check if the ID is in `found_ids`
- [x] Keep only IDs that are in found_ids, preserving order
- [x] Remove duplicates while maintaining order (use dict.fromkeys() or manual tracking)
- [x] Return the list of verified IDs

**Why this approach:** Regex finds all IDs in the reply text. Set lookup is O(1) for checking if an ID was found. Dict.fromkeys() deduplicates while preserving insertion order.

## Step 5: Test search() and found_rule_ids()
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
- [x] Verify all pass

## Step 6: Run full test suite
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)
- [x] Check the summary line shows all passed

## Step 7: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"

## Step 8: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001
- [x] Verify citations list only contains rule IDs mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears

## Step 9: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS
- [x] Fix any issues if they appear

## Step 10: Write test report
- [x] Document test results with actual output
- [x] Confirm all success criteria met
