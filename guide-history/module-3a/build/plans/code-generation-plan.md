# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after the `SearchHandbookInput` class (around line 24)
- [x] Make it inherit from `BaseModel`
- [x] Leave the body empty with just `pass` to signal zero fields accepted
- [x] Add a docstring: "The checked input of get_my_expense_claims (accepts no fields)."

**Why this order:** Define the input model before the tool function that uses it, following the pattern of `SearchHandbookInput` before `search_handbook`.

### Step 2: Add the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator after the "Module 3a" comment (line 42)
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Add comprehensive docstring for the AI model that describes:
  - What the tool does (retrieves the authenticated employee's own expense claims)
  - That it takes no input
  - Return format: JSON list of claims, newest first
  - Each field and its format: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (integer rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD)

**Why this order:** The decorator and signature come before the implementation, standard Python practice.

### Step 3: Extract and validate the asker_id
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Check `if asker_id is None:` and raise `ValueError("No asker_id provided in request meta")`
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)` for audit logging

**Why this order:** Validate inputs first, before doing any file I/O, so the function fails fast if the request is invalid.

### Step 4: Read and filter the expense claims CSV
- [x] Import `csv` module at the top of the file (add to existing imports)
- [x] Open `data/expense_claims.csv` with UTF-8 encoding using `with open(...) as f:`
- [x] Use `csv.DictReader(f)` to parse rows as dictionaries
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

**Why this order:** Read the data before sorting, natural data processing flow.

### Step 5: Sort claims by submitted_on date, newest first
- [x] Sort the filtered claims list by `row["submitted_on"]` in reverse (descending) order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why this order:** Sort after filtering (smaller dataset) but before formatting.

### Step 6: Convert amounts to integers and return JSON
- [x] Loop through sorted claims and convert `claim["amount"]` from string to integer
- [x] Keep all other fields as strings (dates stay YYYY-MM-DD format from CSV)
- [x] Return `json.dumps(claims, ensure_ascii=False)` to serialize as JSON

**Why this order:** Format the data last, right before returning, so we return exactly what the requirements specify.

### Step 7: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it returns only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it returns EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all 8 checks pass

**Why this order:** Test after all code is written to verify the complete implementation.
