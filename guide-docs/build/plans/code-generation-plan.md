# Code Generation Plan — Module 5

This plan lists the steps to implement the four functions in `links.py`. Each step has a checkbox that will be marked when the step is complete.

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for claim ID pattern validation

## Step 2: Implement `sign()` function
- [x] Encode the payload as UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Convert the digest to lowercase hexadecimal string using `.hexdigest()`
- [x] Return the 64-character hex string

## Step 3: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots to form the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Append the signature as the fourth part: `payload + "." + signature`
- [x] Return the complete token

## Step 4: Implement `check_token()` function — Part A: Parse and validate structure
- [x] Split the token on dots; check that there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`
- [x] Validate signature is exactly 64 lowercase hex characters using regex `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement `check_token()` function — Part B: Verify signature
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare expected signature with the token's signature using `hmac.compare_digest()`
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token()` function — Part C: Check expiry
- [x] Convert expiry_str to an integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 7: Implement `record_decision()` function
- [x] Write the SQL UPDATE statement with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with parameters `(new_status, claim_id)`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if row count is 1, `False` if 0
- [x] Do not call `conn.commit()`

## Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py`
- [x] Verify all tests pass
- [x] If any fail, debug and fix

## Step 9: Run all tests
- [x] Run `uv run pytest`
- [x] Verify all tests pass, including earlier modules
- [x] If any fail, debug and fix

## Step 10: Run integration tests
- [x] Run `uv run approvals.py list` to verify links are shown
- [x] Run `uv run approvals.py decide "<approve_link>"` to record decision
- [x] Run the same command again to verify second click is refused
- [x] Run `uv run check.py` to verify code quality

## Step 11: Write test report
- [x] Document the test results with real output from each command
- [x] Confirm all success criteria are met
