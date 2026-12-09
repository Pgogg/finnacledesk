# Test Report: Module 2 - RAG over the Handbook

## Summary
All tests passed successfully. The three implemented functions correctly parse the handbook, search for relevant passages, and filter citations to prevent hallucinated rule IDs.

## Unit Tests (tests/test_module2.py)

**Test run command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
6 passed, 1 skipped in 1.25s
```

All unit tests passed. The skipped test is `test_live_the_meal_question_finds_fin_001`, which is marked for live testing only.

### Individual Test Results

1. ✅ `test_the_handbook_splits_into_its_12_rules` - PASSED
   - Verified 12 rules extracted from handbook
   - All rule IDs follow the pattern [A-Z]+-\d{3}

2. ✅ `test_each_rule_has_its_id_title_and_text` - PASSED
   - FIN-001 has title "Meals"
   - Text contains "2,500" (the Grade 3 limit)
   - Text does not contain "FIN-003" (boundary is correct)

3. ✅ `test_the_closest_rule_comes_first` - PASSED
   - Fake embedder points question at FIN-003
   - FIN-003 appears first in results
   - Score > 0.99 for exact match

4. ✅ `test_passages_are_best_first_with_all_their_fields` - PASSED
   - Passages ordered by score (descending)
   - All scores in [0, 1] range
   - Each passage has: rule_id, title, text, source, score

5. ✅ `test_only_rule_ids_the_search_found_are_kept` - PASSED
   - Reply mentions FIN-099 (fake) and FIN-001 (found)
   - Only FIN-001 returned
   - Made-up IDs filtered out

6. ✅ `test_a_made_up_rule_is_never_shown_as_a_source` - PASSED
   - Handler gets reply mentioning FIN-099
   - Citations list excludes FIN-099
   - Confidence level is "verified" for FIN-001

## Index Building

**Command:** `uv run build_index.py`

**Result:**
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

The index was successfully built with all 12 rules embedded and stored in ChromaDB.

## Integration Tests

### Test 1: Meal limit question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:**
- ✅ Reply correctly cites FIN-001
- ✅ Citations list contains only FIN-001
- ✅ Confidence level: "verified" with score 0.72
- ✅ Reply includes grade-based limits from the handbook

**Citations returned:**
```json
{
  "id": "FIN-001",
  "title": "Meals",
  "score": 0.72
}
```

### Test 2: Made-up rule question
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
- ✅ Reply correctly states FIN-099 not found in handbook
- ✅ No citations returned (empty list)
- ✅ Confidence level: "unsure"
- ✅ Note: "The answer cites no handbook rule."

**Citations returned:** None (as expected)

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed:
- ✅ Environment variables configured
- ✅ Chat page loads
- ✅ Employees API works
- ✅ Chat API returns reply, steps, usage
- ✅ Gemini answers test question
- ✅ LangSmith tracing configured
- ✅ Handler returns reply
- ✅ Handbook index exists

## Success Criteria Verification

1. ✅ **`uv run pytest tests/test_module2.py` passes** - "6 passed, 1 skipped in 1.25s"

2. ✅ **`uv run build_index.py` ends with "Rules indexed: 12"** - Confirmed in output

3. ✅ **`uv run ask.py "What is my meal limit?" --as E012` cites FIN-001** - Citations list contains only FIN-001

4. ✅ **`uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099** - No citations returned

5. ✅ **`uv run check.py` passes every line** - 8/8 checks passed

## Implementation Notes

### How split_into_rules() works
Uses regex to find all rule headings, then extracts text between consecutive headings. This ensures each rule's text stops exactly at the next heading. Text is preserved with markdown formatting (blockquotes, lists) as-is.

### How search() works
Converts the question to a vector using `embed_question()`, queries ChromaDB for the TOP_K closest passages, and calculates scores as `1 - cosine_distance` clamped to [0, 1]. Results are already ordered best-first by ChromaDB.

### How found_rule_ids() works
Builds a set of rule IDs from the search results, then scans the reply text for rule ID mentions. Only IDs that appear in both the reply AND the search results are kept, in order of first mention, with duplicates removed.

## Conclusion
All three functions are implemented correctly and pass all tests. The RAG system successfully retrieves relevant handbook rules, provides them as context to Gemini, and filters citations to prevent hallucinated sources.
