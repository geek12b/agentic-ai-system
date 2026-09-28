from src.llm import chat
from src.tool_executor import execute_tool
from src.logger import log_agent_run

SYSTEM_PROMPT = """
You are an AI agent that can use tools.
Use the tools according to these rules:
Use calculator for mathematical calculations.
Use get_time when the user asks for the current time or date
in a specific location or timezone.
Use search_research for questions about information in the
scientific research knowledge base.
Use the correct tool with the correct arguments.
If a tool returns an error, inspect the error and retry with
corrected arguments.
Never invent tool results.
When using search_research, preserve the source and page
information returned by the tool. Use citations in this format:
[Source: paper1.pdf, Page: 4]
Do not invent source names or page numbers.
Answer the user's request directly.
Do not mention internal tool usage unless the user asks about it.
Keep the final answer concise and useful.
"""
CALCULATOR_TOOL = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": "Evaluate a mathematical expression.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "A mathematical expression such as 347 * 29.",
                }
            },
            "required": ["expression"],
        },
    },
}
TIME_TOOL = {
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Get the current date and time for a specific timezone.",
        "parameters": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "An IANA timezone such as America/Chicago or Asia/Tokyo.",
                }
            },
            "required": ["timezone"],
        },
    },
}
RESEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "search_research",
        "description": "Search the scientific research knowledge base.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The research question or search query.",
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of research passages to retrieve.",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    },
}
TOOLS = [
    CALCULATOR_TOOL,
    TIME_TOOL,
    RESEARCH_TOOL,
]
MAX_ITERATIONS = 5


def run_agent(user_message, return_trace=False, verbose=False):
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": user_message,
        },
    ]
    trace = []

    for iteration in range(MAX_ITERATIONS):
        response = chat(messages, tools=TOOLS)
        assistant_message = response["message"]

        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls")

        if not tool_calls:
            answer = assistant_message.get("content", "")

            log_agent_run(
                user_message=user_message,
                answer=answer,
                trace=trace,
                iterations=iteration + 1,
            )

            if return_trace:
                return {
                    "answer": answer,
                    "trace": trace,
                }

            return answer

        if verbose:
            print(f"Agent iteration: {iteration + 1}")

        for tool_call in tool_calls:
            tool_name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]

            if verbose:
                print(f"Tool requested: {tool_name}")
                print(f"Arguments: {arguments}")

            result = execute_tool(tool_name, arguments)

            if verbose:
                print(f"Tool result: {result}")

            trace.append(
                {
                    "tool": tool_name,
                    "arguments": arguments,
                    "result": result,
                }
            )

            messages.append(
                {
                    "role": "tool",
                    "content": result,
                }
            )

    answer = (
        f"Agent stopped after reaching the maximum "
        f"of {MAX_ITERATIONS} iterations."
    )

    log_agent_run(
        user_message=user_message,
        answer=answer,
        trace=trace,
        iterations=MAX_ITERATIONS,
    )

    if return_trace:
        return {
            "answer": answer,
            "trace": trace,
        }

    return answer
