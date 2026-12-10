# Requirement Verification Questions - Module 3a

## Questions

### Q1: Error handling for missing asker_id
When the tool is called without an asker_id in the request meta, what exact error message should be raised?

A. "No asker_id provided in request meta"
B. "Missing asker information"
C. "Unable to determine who is asking"
D. Other (please describe)

**Recommended:** A — specific and clear for debugging

**Reason:** The error should tell a developer exactly what went wrong in the request structure.

[Answer]:A

---

### Q2: Return format for employees with no claims
When an employee exists but has no expense claims in the CSV, should the tool return an empty list `[]` or raise an error?

A. Return an empty list `[]`
B. Raise an error saying "No claims found"
C. Return `null`
D. Other (please describe)

**Recommended:** A — return an empty list

**Reason:** No claims is a valid state, not an error. The test `test_an_unknown_employee_gets_no_claims` expects an empty list.

[Answer]:A

---

### Q3: Date sorting order clarification
"Newest first" means sorting by which date field?

A. `expense_date` (when the expense occurred)
B. `submitted_on` (when the claim was submitted)
C. Either, they should be close enough
D. Other (please describe)

**Recommended:** B — `submitted_on`

**Reason:** "Newest" in a claims context typically means most recently submitted, and this is the action the employee took most recently.

[Answer]:B

---

### Q4: Field inclusion in JSON output
Should the tool return all 9 fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) or only the 8 that the test checks?

A. All 9 fields including `decided_by`
B. Only the 8 fields the test verifies
C. All 9, but omit `decided_by` when it's empty
D. Other (please describe)

**Recommended:** A — all 9 fields

**Reason:** The tool should return complete claim data. The test only checks 8 fields but doesn't forbid the 9th. "Decided_by" is useful information.

[Answer]:A

---

### Q5: Amount field format
Should the `amount` field be returned as a number (integer) or a string?

A. Number (integer): `4200`
B. String: `"4200"`
C. String with currency symbol: `"₹4200"`
D. Other (please describe)

**Recommended:** A — number (integer)

**Reason:** The CSV contains plain numbers. JSON can represent numbers natively, making them easier for the AI model to compare and calculate with.

[Answer]:A

---

### Q6: Logging detail level
What should be logged to stderr when the tool is called?

A. Only the asker_id: `"get_my_expense_claims called by E017"`
B. Asker_id and claim count: `"get_my_expense_claims called by E017, found 1 claim"`
C. No logging at all
D. Other (please describe)

**Recommended:** A — log asker_id only

**Reason:** Follows the pattern in `search_handbook`. Keeps logs simple while providing audit trail of who accessed what tool.

[Answer]:A

---

## Assumptions

1. **CSV file location**: The expense claims data is in `data/expense_claims.csv` relative to the project root, matching the existing project structure.

2. **Employee validation**: The tool does NOT need to verify that the asker_id exists in `data/employees.csv`. An unknown employee ID simply returns zero claims (per test `test_an_unknown_employee_gets_no_claims`).

3. **CSV encoding**: The CSV file uses UTF-8 encoding, consistent with the existing project's handling of text files.

4. **Tool availability**: The tool will be listed by the MCP server immediately after being added, without requiring server restart during development (FastMCP auto-reloads).

5. **Empty Pydantic model**: An input model with no fields is declared as `class GetMyExpenseClaimsInput(BaseModel): pass`, signaling to both FastMCP and the tests that the tool accepts zero arguments.

6. **Date format preservation**: Dates in the CSV are already in YYYY-MM-DD format and will be returned as-is in the JSON output (as strings).
