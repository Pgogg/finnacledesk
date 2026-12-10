# Audit Trail: Module 4

## Start, 2026-12-10T16:30:13Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code: claim_rules.py with the empty decide_claim() function and its docstring contract, claim_decision.py that gathers inputs and adds desk guardrails, and test_module4.py with the locked tests. Created guide-docs structure and guide-state.md.
**Decision:** Moving to Requirements stage to ask clarification questions.

## Requirements, 2026-12-10T16:33:58Z
**Student said:** "i have answered the qsns now approve and continue"
**Done:** Wrote requirements.md with goal, four functional requirements (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicates, decision priority), four guardrails (pure function, conservative approval, accurate audit trail, refuse duplicates first), and how each will be tested.
**Decision:** Requirements approved. All four checklist items PASS.

## Execution Plan, 2026-12-10T16:35:19Z
**Student said:** "i have answered the qsns now approve and continue"
**Done:** Wrote execution-plan.md listing the one file to change (claim_rules.py), the tests to run (unit, regression, integration, code quality), and what we will not do (change given files, add AI/files/database, add extra features).
**Decision:** Execution plan approved. Both checklist items PASS.

## Code Generation Plan, 2026-12-10T16:35:44Z
**Student said:** "i have answered the qsns now approve and continue"
**Done:** Wrote code-generation-plan.md with 13 steps: parse dates, build duplicate set, normalize vendors, check the three rules, determine decision priority, return result, run all four test suites.
**Decision:** Code generation plan approved. All three checklist items PASS.

## Code and Test Run, 2026-12-10T17:06:26Z
**Student said:** "now continue coding and testing"
**Done:** Implemented decide_claim() with all 9 steps in claim_rules.py. Ran all tests: 11 module 4 tests passed, 43 total tests passed including earlier modules, RC-14 filed as E012 approved automatically (AUTO-001), and 8/8 code quality checks passed.
**Decision:** Code and test run complete. All four checklist items PASS.

## Finish, 2026-12-10T17:06:43Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Updated guide-state.md to Finish stage and audit.md with Code and Test Run entry. Ready to stage files, check for keys, and commit.
**Decision:** Proceeding to stage and commit.

