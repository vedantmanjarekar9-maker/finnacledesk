"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    contents: list  # the conversation so far
    tool_calls: list  # the tools the last AI reply asked for
    reply: str
    steps: list
    tool_results: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    tools = await model_tools.list_tools(session)

    async def model_node(state: AgentState) -> dict:
        result = await model_tools.call_model(state["contents"], tools)
        number = state["ai_calls"] + 1
        usage = result["usage_metadata"]
        return {
            "contents": state["contents"] + [result["content"]],
            "tool_calls": result["tool_calls"],
            "reply": result["text"],
            "steps": state["steps"] + [model_tools.ai_step(number, result)],
            "ai_calls": number,
            "input_tokens": state["input_tokens"] + usage["input_tokens"],
            "output_tokens": state["output_tokens"] + usage["output_tokens"],
            "total_tokens": state["total_tokens"] + usage["total_tokens"],
        }

    async def tools_node(state: AgentState) -> dict:
        replies, steps, results = [], [], []
        for call in state["tool_calls"]:
            start = time.time()
            try:
                data: Any = await model_tools.call_tool(session, call.name, dict(call.args or {}), asker_id)
                results.append({"name": call.name, "data": data})
            except Exception as error:  # tell the model, so it can answer without this tool
                data = error
            replies.append((call, data))
            steps.append(model_tools.tool_step(call.name, data, round(time.time() - start, 2)))
        return {
            "contents": state["contents"] + [model_tools.tool_reply(replies)],
            "steps": state["steps"] + steps,
            "tool_results": state["tool_results"] + results,
        }

    def route(state: AgentState) -> str:
        """The edge only chooses where to go next; it never changes the state."""
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route, ["tools", END])
    graph.add_edge("tools", "model")

    state = await graph.compile().ainvoke({
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tool_calls": [], "reply": "", "steps": [], "tool_results": [],
        "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
    })
    return {key: state[key] for key in
            ("reply", "steps", "ai_calls", "input_tokens", "output_tokens", "total_tokens", "tool_results")}
