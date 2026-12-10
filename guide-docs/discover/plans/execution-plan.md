# Execution Plan - Module 3a

## Files to Add
None. All work happens in existing files.

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after line 42, below the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server file where tools are declared. The module prompt specifies this file.

**Changes:**
- Add a Pydantic input model `GetMyExpenseClaimsInput` with no fields (empty class body with `pass`)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes a `ctx: Context` parameter to access request metadata
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises `ValueError` if `asker_id` is None
  - Reads `data/expense_claims.csv` using Python's `csv` module
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts by `submitted_on` date descending
  - Returns JSON string with the list of claim dictionaries
  - Logs to stderr using `logger.info()`

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
**What it tests:** All 7 test cases in the locked test file, covering tool existence, zero inputs, claims filtering, sorting, field completeness, missing asker error, and unknown employee handling.

**Expected:** All 7 tests pass.

### 2. `uv run tools_check.py --as E017`
**What it tests:** The tool returns only E017's claims when called as that employee.

**Expected:** Output shows 1 claim with claim_id EXP-0033 and employee_id E017.

### 3. `uv run tools_check.py --as E012`
**What it tests:** The tool returns only E012's claims in newest-first order.

**Expected:** Output shows 2 claims with claim_ids EXP-0031 and EXP-0027, both with employee_id E012.

### 4. `uv run check.py`
**What it tests:** All existing project checks (environment settings, endpoints, Gemini API, handler, handbook index).

**Expected:** All checks pass (8/8).

## What We Will NOT Do
- Change `mcp_runtime.py`, `tests/test_module3a.py`, or any data files (these are given)
- Add validation that asker_id exists in `data/employees.csv` (unknown employees simply get zero claims)
- Add any filtering, aggregation, or write operations (read-only tool returning raw claims)
- Change the pinned version of `mcp` in `pyproject.toml` (stays at 1.30.0)
- Add user stories (this module's prompt does not ask for them)
