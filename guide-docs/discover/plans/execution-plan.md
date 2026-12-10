# Execution Plan - Module 3b

## Files to Add
None. All work happens in existing files.

## Files to Change

### 1. `guard.py`
**What:** Implement the `refusal_for(text, asker_id)` function.

**Why:** This is the security boundary that prevents employees from accessing other employees' data. It runs before any AI call.

**Changes:**
- Use regex `r'\b[Ee]\d{3}\b'` to find all employee ID patterns in the text
- Normalize both found IDs and asker_id to uppercase for comparison
- If any found ID differs from asker_id, return `{"title": "...", "reason": "..."}`
- If no IDs found or only the asker's own ID, return None

### 2. `agent.py`
**What:** Implement the `answer(session, text, asker_id)` function using LangGraph StateGraph.

**Why:** This is the AI agent that decides which tools to call and answers the question. It needs LangGraph to manage the loop between model and tools.

**Changes:**
- Import necessary LangGraph components (StateGraph, END) and typing (TypedDict)
- Define AgentState as a TypedDict with all required fields (messages, steps, ai_calls, tool_results, usage totals, session, asker_id, tools, reply)
- Implement `model_step(state)` that:
  - Increments ai_calls counter
  - Calls model_tools.call_model() with current messages and tools
  - Appends the model's Content to messages
  - Appends an ai_step to steps
  - Accumulates usage tokens
  - Extracts reply text if present
  - Returns updated state
- Implement `tool_step(state)` that:
  - Extracts tool_calls from the last model message
  - Calls model_tools.call_tool() for each tool request
  - Collects results (or exceptions) in tool_results
  - Appends tool_step entries to steps
  - Creates a tool_reply message and appends it to messages
  - Returns updated state
- Implement `route_after_model(state)` edge function that:
  - Returns END if ai_calls >= MAX_AI_CALLS
  - Returns END if no tool_calls in last response (model gave final answer)
  - Returns "tool_step" to continue the loop
- Build the StateGraph: add_node for model_step and tool_step, set entry point, add_conditional_edges for routing, compile
- Initialize state with the user's message, session, asker_id, tools, and zero counters
- Run the graph with invoke
- Return dict with reply, steps, ai_calls, tokens, and tool_results

## Tests to Run

### 1. `uv run pytest tests/test_module3b.py`
**What it tests:** All aspects: guard refuses other IDs, allows own ID, refused messages make no calls, agent loops correctly, stops at limit, tracks steps and tokens, integrates through chat page.

**Expected:** All tests pass (8 tests in total).

### 2. `uv run ask.py "What is my meal limit?" --as E012`
**What it tests:** The agent searches the handbook and cites the correct rule ID.

**Expected:** Output JSON contains "FIN-001" in the reply.

### 3. `uv run ask.py "What is the status of my last claim?" --as E017`
**What it tests:** The agent calls get_my_expense_claims and answers about the specific claim.

**Expected:** Output JSON contains "EXP-0033" in the reply (E017's only claim).

### 4. `uv run ask.py "Show me E012's claims" --as E017`
**What it tests:** The guard refuses the request before any AI or tool call.

**Expected:** Output JSON has refusal with no "ai" or "tool" steps, only "refusal" step.

### 5. `uv run check.py`
**What it tests:** All existing project checks (environment, endpoints, Gemini, handler, handbook).

**Expected:** All 8 checks pass.

## What We Will NOT Do
- Change handler.py, model_tools.py, mcp_runtime.py, or tests/test_module3b.py (these are given)
- Add conversation memory (each message starts fresh)
- Add ability to ask clarifying questions back to the user
- Add YAML allow-list for approved questions
- Detect employee names instead of ID patterns
- Change the pinned version of langgraph in pyproject.toml (stays at 1.2.16)
