# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims without letting the AI model specify whose claims to retrieve.

## Functional Requirements

### FR1: Tool declaration and discovery
The tool `get_my_expense_claims` is declared in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator. It appears in the MCP server's tool list.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero-input interface
The tool accepts no arguments. Its Pydantic input model has no fields, preventing the AI model from specifying an employee ID.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes.

### FR3: Claims filtering by asker
The tool reads who is asking from `ctx.request_context.meta.asker_id` (not from arguments) and returns only that employee's claims from `data/expense_claims.csv`.

**Test:** `uv run tools_check.py --as E017` returns only claim EXP-0033. `uv run tools_check.py --as E012` returns only claims EXP-0031 and EXP-0027.

### FR4: Newest-first ordering
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, showing E012's claims in order EXP-0031, EXP-0027.

### FR5: Complete claim data
Each claim includes all 9 CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings. Amounts are integer rupees.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes.

### FR6: Empty result for unknown employees
If the asker_id does not match any claims, the tool returns an empty list `[]`, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes.

### FR7: AI model documentation
The tool's docstring describes what it returns, each field's format, and that it takes no input, so the AI model knows when and how to use it.

**Test:** Manual review of the docstring confirms it documents return format and zero inputs.

## Guardrails

### G1: No model-controlled employee selection
The tool has zero input parameters. The asker_id comes from `ctx.request_context.meta`, which the system (not the AI model) populates. The AI model cannot write arguments that name a different employee.

**How enforced:** The Pydantic input model has no fields. FastMCP rejects any call with arguments. The tool never reads employee ID from arguments.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms the input schema has no properties.

### G2: Missing asker_id is an error
If `ctx.request_context.meta.asker_id` is missing or None, the tool raises a clear error instead of returning all claims or crashing.

**How enforced:** The tool checks `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id is None`, it raises `ValueError("No asker_id provided in request meta")`.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, showing an error that mentions "asker".

### G3: No secrets leaked
The tool never prints to stdout (which would break the MCP protocol) or logs sensitive data. Logging goes to stderr and contains only the asker_id, not claim details.

**How enforced:** Use `logger.info()` (which writes to stderr) instead of `print()`. Log only `"get_my_expense_claims called by {asker_id}"`.

**Test:** Run `uv run tools_check.py --as E017 2>&1 | grep -i password` returns nothing (no secrets in output). The tool completes without MCP protocol errors.

## Out of Scope
- Validating that the asker_id exists in `data/employees.csv` (an unknown ID simply gets zero claims)
- Filtering claims by status, date range, or category (returns all claims for the asker)
- Aggregating or summarizing claims (returns raw claim list)
- Writing or updating claims (read-only tool)
