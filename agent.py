"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's conversation loop."""
    conversation: list[types.Content]
    tools: list[dict]
    session: ClientSession
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list  # tool calls from the last model response


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    conversation = state["conversation"]
    tools = state["tools"]
    
    # Call the model
    result = await call_model(conversation, tools)
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Store the reply text
    state["reply"] = result["text"]
    
    # Add the AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool calls for routing decision
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Execute all requested tool calls and add their results to the conversation."""
    tool_calls = state["tool_calls"]
    session = state["session"]
    asker_id = state["asker_id"]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool through MCP
            result = await call_tool(session, call.name, call.args, asker_id)
            calls_and_results.append((call, result))
            
            # Store the result
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Add the tool step
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, result, seconds))
        except Exception as e:
            # Store the error
            calls_and_results.append((call, e))
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, e, seconds))
    
    # Build the tool reply message for the conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear tool_calls so routing knows they're done
    state["tool_calls"] = []
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tools or end the conversation."""
    # Continue to tools if the model requested them AND we haven't hit the limit
    if state.get("tool_calls") and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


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
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize the conversation with the user's message
    initial_conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": initial_conversation,
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
