# Requirement Verification Questions - Module 3b

## Questions

### Q1: Staff ID pattern matching scope
Should the guard detect employee IDs only in the exact format E012/e012 (letter E + 3 digits), or also patterns like E12, E0012, or other variations?

A. Only E + exactly 3 digits (case-insensitive)
B. E + any number of digits
C. Any letter + 3 digits
D. Other (please describe)

**Recommended:** A — E + exactly 3 digits (case-insensitive)

**Reason:** The CSV shows employee_id as E012, E013, etc. (always E + 3 digits). Matching too broadly could false-positive on unrelated text like "section E1" or "level 3".

[Answer]:

---

### Q2: Multiple employee IDs in one message
If a message mentions multiple employee IDs (e.g., "Compare E012's and E013's claims"), should the guard refuse if ANY of them is not the asker's?

A. Refuse if ANY employee ID mentioned is not the asker's
B. Refuse only if ALL employee IDs are different from the asker's
C. Allow it if at least one is the asker's
D. Other (please describe)

**Recommended:** A — refuse if ANY employee ID is not the asker's

**Reason:** The security requirement is absolute: "an employee must never see someone else's claims." Even mentioning another employee's ID in context with claims is risky.

[Answer]:A

---

### Q3: Refusal message tone
What tone should the refusal message use?

A. Direct and security-focused: "You can only view your own expense claims for security reasons."
B. Polite suggestion: "I can only help with your own claims. Would you like to see yours instead?"
C. Technical explanation: "Access denied: employee ID mismatch in request."
D. Other (please describe)

**Recommended:** A — direct and security-focused

**Reason:** This is a security boundary, not a feature limitation. The employee should understand it's a policy, not a technical issue they can work around.

[Answer]:A

---

### Q4: Agent state structure
What fields should the agent's state TypedDict contain?

A. Only: messages (list of Content), steps (list), ai_calls (int), tool_results (list), usage totals
B. Add: reply (str), session (ClientSession), asker_id (str), tools (list)
C. Minimal: just messages and ai_calls
D. Other (please describe)

**Recommended:** B — include session, asker_id, tools, and all tracking fields

**Reason:** The state needs everything both steps require. The model step needs the session and asker_id; both steps update messages, steps, and usage; the final return needs reply extracted from messages.

[Answer]:B

---

### Q5: When to stop the agent loop
The agent should stop when which conditions are met?

A. ai_calls >= MAX_AI_CALLS OR model returns text (not just tool calls)
B. ai_calls >= MAX_AI_CALLS only
C. ai_calls >= MAX_AI_CALLS OR no tool_calls in last response OR model returns text
D. Other (please describe)

**Recommended:** A — stop after MAX_AI_CALLS or when model gives text answer

**Reason:** The model signals it's done by returning text instead of tool calls. We also need a hard limit for cost control. If the model only asks for tools without text, we keep going until the limit.

[Answer]:A

---

### Q6: Tool execution error handling
When a tool call fails (raises an exception), should the agent:

A. Pass the error message back to the model as a function_response with "error" field, let model try again
B. Stop the agent and return the error to the user
C. Skip that tool and continue with other tool calls in the same batch
D. Other (please describe)

**Recommended:** A — pass error to model, let it try again

**Reason:** The model might be able to recover by calling a different tool or rephrasing. The test checks tool_results includes both successes and failures, suggesting errors should be handled gracefully within the loop.

[Answer]:A

---

## Assumptions

1. **Employee ID format**: Employee IDs in data/employees.csv follow the pattern E + exactly 3 digits (E012, E017, etc.). The guard checks for this pattern case-insensitively in the user's message text.

2. **Guard runs before agent**: The guard's check happens in handler.py before any MCP connection is opened, so refused messages cost nothing and make zero AI or tool calls.

3. **LangGraph structure**: The agent uses LangGraph's StateGraph with two nodes (model_step and tool_step) and conditional edges. The state is a TypedDict, and compile() is called once to create the runnable graph.

4. **Message format**: Gemini expects a list of Content objects with role and parts. The conversation starts with the user's message and grows as we append the model's responses and tool results.

5. **Tool calls are batched**: When the model requests multiple tools in one response, they are all executed in the tool_step before returning to the model, as a single tool_reply() message.

6. **Empty reply at limit**: If the agent stops after MAX_AI_CALLS without the model providing a text answer, the reply field is an empty string "", and handler.py will replace it with FINANCE_TEAM_REPLY.

7. **Steps order**: Steps are appended to the state's steps list in chronological order: ai_step after each call_model, tool_step after each call_tool.

8. **Usage accumulation**: input_tokens, output_tokens, and total_tokens are accumulated across all AI calls in the agent loop, returned in the final result dict.

9. **Tool results tracking**: tool_results is a list of dicts with "name" and "data" fields. For errors, "data" is the exception object itself, not a string.

10. **No conversation memory**: The agent starts fresh with just the current message. History from ask.py --continue is loaded but not passed to the agent in Module 3b (noted in ask.py comments).
