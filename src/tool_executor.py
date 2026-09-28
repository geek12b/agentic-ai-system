from tools.calculator import calculator
from tools.time_tool import get_time
from tools.rag_tool import search_research

TOOLS = {
    "calculator": calculator,
    "get_time": get_time,
    "search_research": search_research,
}

def execute_tool(tool_name, arguments):
    if tool_name not in TOOLS:
        return f"Tool error: unknown tool '{tool_name}'"

    if not isinstance(arguments, dict):
        return "Tool error: tool arguments must be a JSON object"

    tool_function = TOOLS[tool_name]

    try:
        result = tool_function(**arguments)
        return str(result)

    except TypeError as error:
        return f"Tool argument error: {error}"

    except Exception as error:
        return f"Tool execution error: {error}"
