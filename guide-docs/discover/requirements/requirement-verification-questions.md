# Requirement Verification Questions: Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the blockquotes (lines starting with `>`) and list items as-is, or strip the `>` prefix first?

**A.** Keep the markdown as-is, including `>` prefixes (matches the saved format)  
**B.** Strip the `>` prefixes to get clean text (easier to read)  
**C.** Convert to plain text without any markdown formatting  
**D.** Other (please describe)

**Recommended: A** — The test checks for "2,500" in FIN-001's text, and the saved handbook uses blockquotes. Keeping markdown preserves structure.

[Answer]: **A.** Keep the markdown as-is, including `>` prefixes (matches the saved format)

---

## Question 2: Score clamping
The score formula is `1 - cosine_distance`. If Chroma returns a negative distance (shouldn't happen but could due to floating point), should we:

**A.** Clamp to [0, 1] range (max(0, min(1, score)))  
**B.** Trust Chroma and allow any value  
**C.** Raise an error if outside [0, 1]  
**D.** Other (please describe)

**Recommended: A** — The requirement says "kept between 0 and 1". Clamping is defensive and handles edge cases.

[Answer]: **A.** Clamp to [0, 1] range (max(0, min(1, score)))

---

## Question 3: Rule ID matching in found_rule_ids()
When matching rule IDs in the reply, should we:

**A.** Match case-sensitively (FIN-001 only, not fin-001)  
**B.** Match case-insensitively (FIN-001 or fin-001)  
**C.** Match with word boundaries only (FIN-001 in text, not in AFIN-001X)  
**D.** Other (please describe)

**Recommended: A with C** — The RULE_ID pattern is uppercase letters. We should match case-sensitively with word boundaries to avoid false matches.

[Answer]: **A.** Match case-sensitively (FIN-001 only, not fin-001)

---

## Question 4: Multiple mentions of same rule ID
If the reply mentions FIN-001 three times, should `found_rule_ids()` return:

**A.** FIN-001 only once (deduplicated list)  
**B.** FIN-001 three times (preserving all mentions)  
**C.** Other (please describe)

**Recommended: A** — The docstring says "in the order the reply first names them", implying each ID appears once at its first position.

[Answer]: **A.** FIN-001 only once (deduplicated list)

---

## Question 5: Empty search results
If Chroma returns fewer than TOP_K results (or none), should `search()`:

**A.** Return whatever Chroma gives, even if empty  
**B.** Raise an error  
**C.** Return a default passage  
**D.** Other (please describe)

**Recommended: A** — The handler already checks if passages exist. Returning an empty list is clean and lets the caller decide.

[Answer]: **A.** Return whatever Chroma gives, even if empty

---

## Question 6: Rule heading format variations
If the handbook has a heading without the expected `### **` format (edge case), should `split_into_rules()`:

**A.** Skip it (only rules matching RULE_ID_PATTERN are extracted)  
**B.** Try to parse it anyway  
**C.** Raise an error  
**D.** Other (please describe)

**Recommended: A** — The pattern is given and specific. Only matching rules are extracted; the rest is ignored.

[Answer]: **A.** Skip it (only rules matching RULE_ID_PATTERN are extracted)

---

## Assumptions
1. The handbook structure is stable: each rule has a level-3 heading (`###`) with the pattern `### **RULE-ID Title**`.
2. Chroma's `query()` method returns results with a `distances` field containing cosine distances.
3. The `full_content` field is what gets embedded and must be exactly `"{rule_id} {title}\n\n{text}"`.
4. Handler.py already has the logic to filter citations based on `found_rule_ids()`, so our function just needs to return the correct list.
5. Tests use the saved handbook in `handbook/finance-policy.md` which has already been cleaned.
