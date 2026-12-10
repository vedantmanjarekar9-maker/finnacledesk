# Requirements - Module 3b: Guard and Agent

## Goal
Add a security guard that refuses requests for other employees' data before any AI call, and implement an AI agent that uses LangGraph to decide which tools to call, with a hard limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard detects other employee IDs
The guard function `refusal_for(text, asker_id)` searches the message text for employee ID patterns (E followed by exactly 3 digits, case-insensitive, e.g., E012 or e012). If any employee ID found is NOT the asker's own ID, the function returns a refusal dict with "title" and "reason" fields.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` passes for "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when asked by E017.

### FR2: Guard allows the asker's own ID or no ID
If the message mentions no employee IDs, or only mentions the asker's own ID (case-insensitive match), `refusal_for()` returns None to allow the message through.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` passes for "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" when asked by E017.

### FR3: Refused messages make zero AI and tool calls
When the guard refuses a message, handler.py returns a refusal response with one "refusal" step. The agent is never called, so no MCP connection is opened, no AI call is made, and no tools are executed.

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` passes, showing model.calls == 0 and steps == [{"kind": "refusal"}].

### FR4: Agent uses LangGraph StateGraph
The agent function `answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes (model_step and tool_step) and conditional edges. State is a TypedDict containing messages, steps, ai_calls, tool_results, usage totals, session, asker_id, tools, and reply.

**Test:** The agent successfully runs and returns structured data with reply, steps, ai_calls, and tool_results.

### FR5: Agent loops between model and tools
After the model step, a conditional edge checks: if the model requested tools AND ai_calls < MAX_AI_CALLS, route to tool_step; otherwise END. After tool_step, always route back to model_step. This creates a loop where the model can call tools repeatedly until it provides a final answer.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` passes, showing the agent calls the model, then the tool, then the model again (ai_calls == 2).

### FR6: Steps are recorded in chronological order
The state's steps list grows as the agent runs. After each call_model, an ai_step is appended. After each call_tool (even if it fails), a tool_step is appended. The returned steps show exactly what happened and when.

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` passes, showing ["ai", "tool", "ai"] for a one-tool-call scenario.

### FR7: Agent stops after MAX_AI_CALLS
The agent has a hard limit of MAX_AI_CALLS = 4. After the 4th AI call, the conditional edge routes to END regardless of whether the model is still requesting tools. This prevents runaway loops from draining API budget.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes when given a model that never stops requesting tools, showing model.calls <= 4.

### FR8: Usage tokens are accumulated
The state tracks input_tokens, output_tokens, and total_tokens, summing them across all AI calls. The final result dict includes these totals.

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` passes, showing (200, 40, 240) for two AI calls with USAGE = (100, 20, 120) each.

### FR9: Tool results are collected
The state's tool_results list accumulates dicts with "name" and "data" for each tool call. For successful calls, "data" is the tool's return value. For failed calls, "data" is the exception object. The model receives tool errors as function_response with an "error" field and can retry.

**Test:** The agent returns tool_results containing the claims data from get_my_expense_claims, and the test verifies EXP-0033 is in the data.

### FR10: Reply is extracted from final message
After the graph finishes, the reply string is extracted from the last model Content in the messages list. If the agent stopped at MAX_AI_CALLS without a text reply, reply is "".

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` verifies result["reply"] == "Your last claim, EXP-0033, is pending."

### FR11: Real integration through chat page
The agent works through handler.py and main.py's /api/chat route. Multiple messages in a row each get their own fresh MCP connection (via run_with_mcp).

**Test:** `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to /api/chat, each getting a correct reply mentioning EXP-0033.

## Guardrails

### G1: No other employee's data before AI call
The guard's refusal logic runs in handler.py BEFORE opening an MCP connection or calling the agent. The employee ID pattern check is code, not a prompt, so it cannot be bypassed by prompt injection or persuasion. If the message names another employee's ID, the function returns immediately without making any AI or tool calls.

**How enforced:** guard.refusal_for() uses a regex to find all matches of r'\b[Ee]\d{3}\b' in the text. If any match (after normalization to uppercase) differs from asker_id.upper(), it returns a refusal dict. handler.py checks this result before calling agent.answer().

**Test:** Success criterion 4 shows "Show me E012's claims" --as E017 is refused with zero AI calls and zero tool calls in the steps.

### G2: Hard limit on AI calls per message
The agent enforces MAX_AI_CALLS = 4 in code, not in a prompt. After the 4th call_model, the routing edge goes to END even if the model is still requesting tools. The state's ai_calls counter increments in the model_step before calling the model, ensuring the check is accurate.

**How enforced:** The routing function after model_step checks `state["ai_calls"] >= MAX_AI_CALLS`. If true, return END. The counter is incremented inside model_step (a node), not in an edge, so LangGraph persists the change.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives a model that always requests tools and verifies model.calls <= 4.

### G3: State changes only in nodes
LangGraph ignores state changes made in edge functions (routing logic). All state modifications happen inside model_step and tool_step nodes. The routing edges only return the name of the next node or END.

**How enforced:** The conditional edge functions are pure: they read state and return a string. They do not modify state. All append operations (messages, steps, tool_results) and counter increments (ai_calls, tokens) happen in async def model_step(state) and async def tool_step(state).

**Test:** The reply is not empty, proving state changes in nodes are persisted. If state were changed in an edge, test_the_agent_calls_the_tool_then_answers would fail with an empty reply.

## Out of Scope
- Conversation memory across messages (each message starts fresh with just its own text)
- Asking clarifying questions back to the user (the agent always tries to answer with available tools)
- YAML allow-list of approved questions (mentioned in rules as part of the full build, not Module 3b)
- Detecting employee names instead of IDs (the guard only checks ID patterns like E012)
- Resuming from a partial state if the agent crashes (each run is independent)
