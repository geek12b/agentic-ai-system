import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.llm import chat
CALCULATOR_TOOL = {
"type": "function",
"function": {
"name": "calculator",
"description": "Calculate the result of a mathematical expression.",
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
messages = [
{
"role": "user",
"content": "What is 347 * 29? Use the calculator tool.",
}
]
response = chat(
messages,
tools=[CALCULATOR_TOOL],
)
print(response)
