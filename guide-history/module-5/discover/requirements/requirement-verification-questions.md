# Requirements Verification Questions — Module 5

Before I write the requirements, I need to clarify a few implementation details. Each question has options A–D and an "Other" option. I've marked my recommendation with ⭐ and explained why.

---

## Question 1: Token expiry boundary condition
When checking if a link has expired, should a token whose expiry time equals `now` (the current timestamp) be considered expired or still valid?

**A.** ⭐ Expired (time >= expiry means expired)  
**B.** Still valid (time > expiry means expired)  
**C.** Either is acceptable  
**D.** Check the test file to see what it expects  
**E.** Other (please describe)

**Recommendation:** A. The test file has `assert check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which shows that when now equals the expiry, the token should be expired. This matches typical security practice where "valid until" means strictly before that time.

[Answer]:
**A.** ⭐ Expired (time >= expiry means expired) 

---

## Question 2: Claim ID format validation
Should `check_token()` validate that the claim_id part matches the pattern "EXP-" followed by digits (like EXP-0035)?

**A.** ⭐ Yes, validate the pattern strictly  
**B.** No, accept any non-empty string as the claim_id  
**C.** Only check that it starts with "EXP-"  
**D.** Check the pattern but accept it even if wrong  
**E.** Other (please describe)

**Recommendation:** A. The docstring says "claim IDs look like EXP-0035" and the test shows this pattern. Validating strictly prevents malformed tokens from passing initial checks.

[Answer]:
**A.** ⭐ Yes, validate the pattern strictly 

---

## Question 3: Decision value validation
Should `check_token()` validate that the decision is exactly "approve" or "reject"?

**A.** ⭐ Yes, only "approve" or "reject" are valid  
**B.** Accept any non-empty string  
**C.** Accept approve, reject, or any other lowercase word  
**D.** Don't validate, just extract and return  
**E.** Other (please describe)

**Recommendation:** A. The docstring says "the decision is approve or reject" and the test only uses these two values. `approvals.py` has `DECISIONS = {"approve": "approved", "reject": "rejected"}` which confirms only these two are expected.

[Answer]:**A.** ⭐ Yes, only "approve" or "reject" are valid 

---

## Question 4: Expiry timestamp validation
Should `check_token()` validate that the expiry is a reasonable timestamp (e.g., between 1000000000 and 9999999999, covering years 2001–2286)?

**A.** Only check it's all digits (1 to 12 digits as the test suggests)  
**B.** ⭐ Check it's all digits with reasonable bounds  
**C.** Accept any integer value including negative  
**D.** Parse as int and accept anything that doesn't raise ValueError  
**E.** Other (please describe)

**Recommendation:** A or B are both reasonable. The docstring says "the expiry is digits" and the test `test_badly_formed_token_is_refused` checks structure but not range. I lean toward A (simpler) unless you prefer bounds checking for defense in depth.

[Answer]:**A.** Only check it's all digits (1 to 12 digits as the test suggests)  

---

## Question 5: Signature case sensitivity
The signature is "64 lower-case hexadecimal characters". Should `check_token()` reject tokens with uppercase hex characters?

**A.** ⭐ Yes, reject uppercase (strict validation)  
**B.** Accept both upper and lowercase (normalize before comparing)  
**C.** The sign() function should produce lowercase, but check_token can accept either  
**D.** Other (please describe)

**Recommendation:** A. The spec says "64 lower-case hexadecimal characters" and the test `test_the_signature_is_hmac_sha256_in_hex` checks `assert all(c in "0123456789abcdef" for c in sign("a", KEY))`. Being strict here prevents accidental bugs.

[Answer]:**A.** ⭐ Yes, reject uppercase (strict validation)  

---

## Question 6: Whitespace handling
Should `check_token()` strip leading/trailing whitespace from the token before validating?

**A.** No, the token must match exactly with no extra whitespace  
**B.** ⭐ Not in check_token itself; `approvals.py` already strips it  
**C.** Yes, strip it inside check_token for robustness  
**D.** Other (please describe)

**Recommendation:** B. Looking at `approvals.py`, the `check_token()` wrapper does `(token or "").strip()` before calling your function. So your `links.check_token()` receives an already-stripped token. No need to strip again.

[Answer]:**B.** ⭐ Not in check_token itself; `approvals.py` already strips it 

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **The secret key is always 32 bytes.** The test uses `KEY = b"k" * 32` and `approvals.py` creates it with `secrets.token_bytes(32)`.

2. **The expiry timestamp is always in UTC seconds since epoch.** `approvals.py` uses `int((issued + timedelta(hours=LINK_HOURS)).timestamp())`.

3. **`record_decision()` doesn't need to check if the claim exists** — if the UPDATE matches zero rows, that's fine, just return False.

4. **The database connection passed to `record_decision()` has foreign keys enabled** (`PRAGMA foreign_keys = ON`), so the claims table structure is enforced.

5. **I should not add any logging or print statements** to the four functions in `links.py` since they're meant to be pure logic functions.

Please fill in your answers and let me know if any assumptions need correction.
