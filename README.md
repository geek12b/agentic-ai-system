# Agentic AI System

A local-first AI agent that uses **LLM-driven tool selection, multi-step tool orchestration, RAG retrieval, error handling, logging, and automated evaluation** to solve tasks beyond simple text generation.

Built with **Python, Ollama, Qwen3, ChromaDB, Sentence Transformers, and Streamlit-ready agent architecture**.

> **Portfolio Project 2 — Agentic AI System**
>
> Project 1 focuses on knowledge retrieval with RAG.
> This project focuses on **reasoning through tasks and taking actions through tools**.

---

## Overview

This project implements an agent from the ground up rather than hiding the core agent loop behind an orchestration framework.

Given a user request, the agent:

1. Receives the request.
2. Determines whether a tool is required.
3. Selects the appropriate tool using structured tool calling.
4. Executes the tool through a centralized tool executor.
5. Feeds the result back to the LLM.
6. Continues the loop when additional actions are required.
7. Produces a final answer.
8. Records the execution for observability and evaluation.

The current version runs locally using **Qwen3 8B through Ollama**.

---

## Key Results

The agent was evaluated across **60 independent evaluations** covering single-tool, multi-tool, research, unsupported, and mixed tasks.

| Metric                  |     Result |
| ----------------------- | ---------: |
| Evaluations             |         60 |
| Tool-selection accuracy |  **98.3%** |
| Tool-execution success  | **100.0%** |
| Task-success rate       |  **96.7%** |

The evaluation harness runs each test case multiple times rather than relying on a single successful demonstration.

---

## Architecture

```text
                         User
                           │
                           ▼
                    ┌─────────────┐
                    │    Agent    │
                    │  Controller │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │    Qwen3    │
                    │    + Ollama │
                    └──────┬──────┘
                           │
                  Structured tool call
                           │
                           ▼
                  ┌─────────────────┐
                  │  Tool Executor  │
                  └────────┬────────┘
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
        Calculator       Time          Research
             │             │             │
             │             │             ▼
             │             │        ChromaDB RAG
             │             │             │
             └─────────────┴─────────────┘
                           │
                           ▼
                    Tool result
                           │
                           ▼
                    Agent / LLM loop
                           │
                           ▼
                      Final answer
```

The architecture intentionally separates:

* **LLM interaction**
* **Agent control loop**
* **Tool execution**
* **Individual tools**
* **Observability**
* **Evaluation**

This makes the system easier to test, extend, and reason about.

---

## Available Tools

### Calculator

Performs mathematical expressions using a restricted Python AST evaluator.

Supported operations include:

* Addition
* Subtraction
* Multiplication
* Division
* Exponentiation
* Modulo
* Unary positive/negative operations

The calculator does **not** use unrestricted `eval()`.

Expressions containing unsupported AST nodes are rejected.

Example:

`347 * 29 → 10063`

---

### Time

Returns the current time for a requested timezone.

Example:

`What time is it in San Francisco?`

The agent can select the time tool and provide the appropriate timezone argument.

---

### Research Search

Connects the agent to the local RAG knowledge base from Project 1.

The tool:

1. Embeds the research query.
2. Searches the ChromaDB vector database.
3. Retrieves relevant passages.
4. Returns source and page metadata.
5. Passes the retrieved information back to the agent.

The agent is instructed to preserve the returned source/page information when answering research questions.

Example citation:

`[Source: paper1.pdf, Page: 4]`

This creates a connection between the **RAG retrieval system** and the **agentic orchestration system**.

---

## Agent Workflow

A typical request follows this loop:

**User request**

↓

**LLM analyzes the request**

↓

**Tool selection**

↓

**Tool execution**

↓

**Tool result returned to the LLM**

↓

**Additional tool call if necessary**

↓

**Final response**

The agent supports multi-tool tasks, where the model can use more than one tool before producing its final answer.

For example, a request can require:

* a mathematical calculation,
* a timezone lookup,
* and research retrieval

within the same agent run.

---

## Engineering Highlights

### Structured Tool Calling

Tools are exposed to the LLM using structured schemas describing:

* tool name
* purpose
* required arguments
* argument types
* optional arguments

The model therefore selects tools through structured function calls rather than relying on manually parsed text.

### Centralized Tool Execution

Tool execution is separated from the agent itself.

The `tool_executor`:

* maps tool names to implementations,
* validates tool requests,
* handles missing or invalid arguments,
* catches execution failures,
* returns results to the agent.

This creates a clean boundary between **decision-making** and **action execution**.

### Error Handling and Retry

The agent is designed to inspect tool errors and retry with corrected arguments when appropriate.

The execution loop also has a maximum iteration limit to prevent uncontrolled agent execution.

### Safe Calculator Execution

The original calculator approach used Python `eval()`.

It was replaced with an AST-based evaluator that explicitly permits supported expression types and rejects arbitrary Python execution.

This prevents expressions such as:

`__import__("os").system(...)`

from being executed.

### Observability

Agent runs are recorded as JSONL records containing information such as:

* timestamp
* user request
* final answer
* number of iterations
* tool calls
* tool arguments
* tool results

This provides a lightweight execution history for debugging and evaluation.

### Automated Evaluation

The project includes an evaluation harness that repeatedly tests:

* tool selection
* tool execution
* final task success

The evaluation includes both single-tool and multi-tool scenarios.

---

## Example

### Mathematical task

**User**

`What is 1234 * 56?`

**Agent**

`The result is 69,104.`

Internally, the agent selects the calculator tool rather than attempting to perform the operation as ordinary text generation.

---

### Research task

**User**

`What does the research literature in my knowledge base say about synthetic OCT-A blood vessel maps?`

The agent can:

1. Select `search_research`.
2. Retrieve relevant passages from the local ChromaDB database.
3. Pass those results back to the LLM.
4. Generate an answer while preserving available source/page metadata.

---

## Project Structure

```text
Second/
│
├── src/
│   ├── agent.py
│   ├── llm.py
│   ├── tool_executor.py
│   └── logger.py
│
├── tools/
│   ├── calculator.py
│   ├── time_tool.py
│   ├── rag_tool.py
│   ├── chat.py
│   ├── test_agent.py
│   ├── test_tool_call.py
│   ├── evaluate_agent.py
│   ├── evaluate_reliability.py
│   └── evaluation_report.py
│
├── tests/
│   ├── test_calculator.py
│   ├── test_time_tool.py
│   └── test_tool_executor.py
│
├── logs/
│   └── agent_runs.jsonl
│
├── docs/
│   └── project-journey.md
│
├── requirements.txt
└── README.md
```

`docs/project-journey.md` contains private development notes and is intentionally excluded from the public repository.

---

## Running Locally

### Requirements

* Python 3.10+
* Ollama
* Qwen3 8B
* ChromaDB knowledge base from Project 1

### Start Ollama

Make sure Ollama is running and the model is available:

`ollama pull qwen3:8b`

### Install dependencies

Create and activate the project virtual environment, then install the dependencies from `requirements.txt`.

### Start the agent

Run:

`python tools/chat.py`

You can then interact with the agent from the terminal.

Type `exit` or `quit` to stop.

---

## Running Tests

Run the unit test suite with:

`python -m unittest discover -s tests -v`

The tests cover the calculator, time tool, and centralized tool execution.

---

## Running the Evaluation

Run the reliability evaluation with:

`python tools/evaluate_reliability.py`

The evaluation executes the predefined test suite repeatedly and produces a JSON report under:

`logs/evaluation_results.json`

The generated logs and evaluation results are intentionally excluded from Git.

---

## Technology Stack

**Language**

* Python

**LLM**

* Qwen3 8B

**Local inference**

* Ollama

**Retrieval**

* ChromaDB
* Sentence Transformers

**Agent architecture**

* Custom Python agent loop
* Structured tool calling
* Centralized tool executor

**Testing & evaluation**

* Python unittest
* Custom reliability evaluation harness
* JSONL execution logging

---

## Current V1 Scope

The goal of V1 is to demonstrate the core mechanics of an agentic system clearly and reliably.

Included:

* Local LLM inference
* Structured tool calling
* Multiple tools
* Multi-tool workflows
* RAG integration
* Tool execution layer
* Error handling
* Retry behavior
* Iteration limits
* Execution logging
* Automated reliability evaluation

The project intentionally does not attempt to implement every production-agent feature.

---

## Roadmap

Future iterations may explore:

* Interactive web UI
* Visual agent execution traces
* More sophisticated evaluation
* Additional tools
* Persistent agent state
* More complex multi-step tasks
* LangGraph-based orchestration
* Cloud LLM integration
* Production-oriented optimization and deployment

The current implementation focuses on understanding and demonstrating the underlying agent architecture before introducing additional orchestration abstractions.

---

## Portfolio Context

This project is the second project in a three-project AI engineering portfolio:

**01 — Local RAG System**

Knowledge retrieval from a research document collection.

**02 — Agentic AI System**

Decision-making, structured tool calling, tool orchestration, and evaluation.

**03 — Deployed AI Application**

A production-oriented application combining AI capabilities with deployment and user-facing infrastructure.

Together, the projects demonstrate a progression from:

**Retrieval → Agentic Reasoning & Actions → Deployment**

