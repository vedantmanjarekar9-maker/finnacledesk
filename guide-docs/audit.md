# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-10T10:59:29Z
**Student said:** "Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing project files and established context
**Decision:** Starting Module 3a workflow

## Requirements, 2026-12-10T11:04:37Z
**Student said:** "NEXT"
**Done:** Created requirement verification questions document with 6 questions and 6 assumptions
**Decision:** Waiting for student to answer questions before writing requirements.md

## Requirements, 2026-12-10T11:09:18Z
**Student said:** "NEXT"
**Done:** Wrote requirements.md with 7 functional requirements and 3 guardrails
**Decision:** Requirements document ready for approval

## Requirements, 2026-12-10T11:16:15Z
**Student said:** "APPROVE"
**Done:** Requirements approved with all checklist items passing
**Decision:** Proceeding to Execution Plan

## Execution Plan, 2026-12-10T11:16:15Z
**Student said:** (implicit from APPROVE)
**Done:** Wrote execution-plan.md specifying changes only to finnacle_mcp_server/server.py
**Decision:** Execution plan ready for approval

## Execution Plan, 2026-12-10T11:18:02Z
**Student said:** "APPROVE"
**Done:** Execution plan approved with all checklist items passing
**Decision:** Proceeding to Code Generation Plan

## Code Generation Plan, 2026-12-10T11:18:02Z
**Student said:** (implicit from APPROVE)
**Done:** Wrote code-generation-plan.md with 7 steps
**Decision:** Code generation plan ready for approval

## Code Generation Plan, 2026-12-10T11:20:41Z
**Student said:** "APPROVE"
**Done:** Code generation plan approved with all checklist items passing
**Decision:** Proceeding to code implementation

## Code and Test Run, 2026-12-10T11:22:56Z
**Student said:** (implicit from APPROVE)
**Done:** Implemented get_my_expense_claims tool and ran all tests
**Decision:** Code and test run complete, ready for student verification

## Code and Test Run, 2026-12-10T11:24:47Z
**Student said:** "DONE APPROVE"
**Done:** Student verified the implementation with done checks
**Decision:** Proceeding to Finish stage

## Finish, 2026-12-10T11:24:59Z
**Student said:** (implicit from DONE APPROVE)
**Done:** Module 3a complete - added secure `get_my_expense_claims` tool to finnacle_mcp_server/server.py
**Decision:** Ready for commit

### Summary
Added the `get_my_expense_claims` MCP tool that returns an employee's own expense claims from data/expense_claims.csv. The tool enforces security by accepting zero inputs - the asker_id comes from request metadata set by the system, never from the AI model's arguments. Claims are returned as JSON, sorted newest first by submitted_on date, with all 9 CSV fields including amounts as integers and dates in YYYY-MM-DD format.

### What was built
- Empty Pydantic input model `GetMyExpenseClaimsInput` to enforce zero parameters
- `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Reads asker from `ctx.request_context.meta.asker_id` using `getattr()`
  - Validates asker_id exists, raising ValueError if missing
  - Filters CSV data to only the asking employee's claims
  - Sorts by submitted_on descending (newest first)
  - Returns JSON with proper field types

### Tests passed
- All 7 pytest tests in tests/test_module3a.py
- tools_check.py verified E017 sees only EXP-0033
- tools_check.py verified E012 sees EXP-0031 and EXP-0027 in correct order
- All 8 checks in check.py passed

### Files changed
- finnacle_mcp_server/server.py: added csv import, GetMyExpenseClaimsInput class, and get_my_expense_claims function

### Suggestion for future work
Consider adding a tool to filter claims by status (pending/approved) or date range once the agent in Module 3b can handle optional parameters.

## Finish, 2026-12-10T11:35:59Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys, printing file names only: git grep --cached -lE "AIza[0-9A-Za-z-]{30}|lsv2[a-z]{2}_". Never open or search .env. If it lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Verified documents up to date, staged all files, ran key check (found nothing), committed with message "Module 3a: the claims tool"
**Decision:** Module 3a complete and committed (commit 07c8019)
