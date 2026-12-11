# Requirements — Module 5: Signed Links and First Click Wins

## Goal
Fill in four functions in `links.py` that secure manager approval links and ensure only the first decision counts. Each link carries a cryptographic signature so it cannot be forged, and a database constraint ensures that if two decisions arrive at the same moment, only one is recorded.

## Functional Requirements

**FR1: Sign a payload with HMAC-SHA256**  
`sign(payload, key)` computes HMAC-SHA256 of the payload string (UTF-8 encoded) using the secret key, and returns it as 64 lowercase hexadecimal characters.

**FR2: Make a signed token**  
`make_token(claim_id, decision, expires_at, key)` assembles the token `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**FR3: Validate token structure and signature**  
`check_token(token, key, now)` parses the token and validates:
- It has exactly four parts separated by dots
- Claim ID matches the pattern `EXP-` followed by one or more digits
- Decision is exactly `approve` or `reject`
- Expiry is 1 to 12 digits
- Signature is exactly 64 lowercase hexadecimal characters
- The signature matches `sign(claim_id.decision.expiry, key)` using constant-time comparison

If any validation fails, return `("invalid", "", "")`.

**FR4: Check expiry**  
If the token is valid but `now >= expires_at`, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

**FR5: Record decision atomically**  
`record_decision(conn, claim_id, new_status)` runs one UPDATE statement:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```
If the row count is 1, return `True` (this click was first). If 0, return `False` (already decided or not waiting). The function does not commit; the caller owns the transaction.

## Guardrails

**G1: Signature comparison is constant-time**  
Signatures are compared using `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte.  
*Enforced by:* Using `hmac.compare_digest()` in `check_token()`.

**G2: First click wins, enforced in one atomic operation**  
Two decisions arriving at the same moment cannot both succeed. The WHERE clause `status = 'manager_review'` means only one UPDATE will match.  
*Enforced by:* The UPDATE's row count deciding the return value. No separate read-then-write that could race.

**G3: The secret key never leaves approvals.py**  
`links.py` receives the key as a parameter but never stores, prints, or logs it.  
*Enforced by:* No global variables, no print/log statements in the four functions.

**G4: Only valid tokens can proceed**  
A token with any character changed, wrong structure, or signed with a different key is rejected before any database operation.  
*Enforced by:* Strict validation in `check_token()` before the decision logic runs.

## How Each Requirement Will Be Tested

**FR1 (sign):** Test checks the output for a known input matches the expected HMAC-SHA256 hex, that different inputs produce different signatures, and all characters are lowercase hex.

**FR2 (make_token):** Test checks the token starts with the claim ID and decision, has three dots, and `check_token()` accepts it.

**FR3 (validate structure and signature):** Tests pass tokens with one character changed in each part (claim ID, decision, expiry, signature), tokens with wrong structure (missing parts, wrong decision value, wrong signature length), and tokens signed with a different key. All must return `("invalid", "", "")`.

**FR4 (check expiry):** Test passes a token with `expires_at = now - 1` and `expires_at = now`, both must return `("expired", claim_id, decision)`.

**FR5 (record decision):** Test creates a database with one claim in `manager_review` status. First call to `record_decision()` returns `True` and updates the row. Second call returns `False` and changes nothing. A call for a claim not in `manager_review` returns `False`.

**Integration tests:**
- `uv run pytest tests/test_module5.py` passes all tests
- `uv run pytest` passes all tests including earlier modules
- `uv run approvals.py list` shows a waiting claim with working links
- `uv run approvals.py decide "<link>"` records the decision once and refuses the second click
- `uv run check.py` passes every line
