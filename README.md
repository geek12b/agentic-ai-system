# Agentic AI System

A **local-first agentic AI system** built from the ground up to demonstrate structured tool calling, multi-tool orchestration, RAG integration, error handling, observability, and automated evaluation.

Built with **Python, Ollama, Qwen3 8B, ChromaDB, Sentence Transformers, and Streamlit**.

> **Portfolio Project 2 — Agentic AI System**
>
> Project 1 focuses on knowledge retrieval with RAG.
> This project focuses on **using an LLM to select tools, execute actions, and coordinate multiple steps to solve a task**.

---

## Overview

This project implements the core agent loop directly in Python rather than hiding the architecture behind an agent framework.

Given a user request, the system:

1. Receives the request.
2. Determines whether tools are required.
3. Selects tools using structured tool calling.
4. Executes tools through a centralized tool executor.
5. Returns tool results to the LLM.
6. Continues the loop when additional actions are required.
7. Produces a final response.
8. Records execution information for observability and evaluation.

The current implementation runs locally using **Qwen3 8B through Ollama**.

The system also provides a **Streamlit interface** that exposes the observable tool-execution flow without exposing hidden model reasoning.

---

## Key Results

The agent was evaluated across **60 independent evaluations** covering single-tool, multi-tool, research, mixed, and unsupported requests.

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
                    ┌─────────────────┐
                    │  Streamlit UI   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Agent Controller │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Qwen3 + Ollama │
                    └────────┬────────┘
                             │
                    Structured tool call
                             │
                             ▼
                    ┌─────────────────┐
                    │  Tool Executor  │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
         Calculator        Time        Research Search
              │              │              │
              │              │              ▼
              │              │          ChromaDB
              │              │           RAG DB
              │              │              │
              └──────────────┴──────────────┘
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
* **User interface**

This creates clear boundaries between **decision-making and action execution**, making the system easier to test and extend.

---

## Available Tools

### 🧮 Calculator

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

### 🕒 Time

Returns the current time for a requested timezone.

Example:

`What time is it in San Francisco?`

The agent selects the time tool and provides the appropriate timezone argument.

---

### 📚 Research Search

Connects the agent to the local RAG knowledge base developed in Project 1.

The tool:

1. Embeds the research query.
2. Searches the ChromaDB vector database.
3. Retrieves relevant passages.
4. Returns source and page metadata.
5. Passes the retrieved information back to the agent.

The agent is instructed to preserve the returned source/page information when answering research questions.

Example citation:

`[Source: paper1.pdf, Page: 4]`

This creates a direct connection between the **RAG retrieval system** and the **agentic orchestration system**.

---

## Agent Workflow

A typical request follows this loop:

```text
User request
     │
     ▼
LLM analyzes request
     │
     ▼
Tool selection
     │
     ▼
Tool execution
     │
     ▼
Tool result returned to LLM
     │
     ├── Additional tool required
     │          │
     │          └──────────► Tool selection
     │
     ▼
Final response
```

The agent supports **multi-tool tasks**, where one user request can require multiple actions before producing the final answer.

For example, a single request can require:

* a mathematical calculation,
* a timezone lookup,
* and research retrieval.

The agent can execute the required tools and combine their results into one response.

---

## Streamlit Interface

The project includes a lightweight Streamlit interface for interacting with the agent.

The interface provides:

* Conversational interaction
* Tool execution status
* Tool inputs
* Tool results
* Number of tool calls
* Total execution time
* Conversation history
* Available-tool information

For example, a multi-tool request can produce an execution trace such as:

```text
Step 1 · Calculator
Status: Success
Input: 6000 / 3
Result: 2000.0

Step 2 · Time
Status: Success
Input: America/Los_Angeles
Result: 2026-09-30 18:41:25
```

The UI intentionally displays **observable execution metadata rather than hidden chain-of-thought reasoning**.

---

## Engineering Highlights

### Structured Tool Calling

Tools are exposed to the LLM using structured schemas describing:

* tool name
* purpose
* required arguments
* argument types
* optional arguments

The model therefore selects tools through structured function calls rather than manually parsed text.

---

### Centralized Tool Execution

Tool execution is separated from the agent itself.

The `tool_executor`:

* maps tool names to implementations,
* validates tool requests,
* handles missing or invalid arguments,
* catches execution failures,
* returns results to the agent.

This creates a clean boundary between **decision-making** and **action execution**.

---

### Error Handling and Retry

The agent is designed to inspect tool errors and retry with corrected arguments when appropriate.

The execution loop also has a maximum iteration limit to prevent uncontrolled agent execution.

---

### Safe Calculator Execution

The calculator uses an AST-based evaluator that explicitly permits supported expression types and rejects arbitrary Python execution.

For example, expressions such as:

`__import__("os").system("whoami")`

are rejected rather than executed.

This provides a controlled execution boundary for mathematical expressions.

---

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

---

### Automated Evaluation

The project includes a reliability evaluation harness that repeatedly measures:

* tool selection
* tool execution
* final task success

The evaluation includes both single-tool and multi-tool scenarios.

The current v1 evaluation consists of **60 total runs**.

---

## Examples

### Mathematical Task

**User**

`What is 1234 * 56?`

**Agent**

`The result is 69,104.`

The agent selects the calculator tool rather than treating the calculation as ordinary text generation.

---

### Multi-Tool Task

**User**

`What is 6000 / 3, and what time is it in San Francisco?`

The agent selects and executes:

1. `calculator`
2. `get_time`

It then combines the results into a single response.

---

### Research Task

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
├── app.py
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

### Install Dependencies

Create and activate the project virtual environment, then install the dependencies from `requirements.txt`.

### Start the Terminal Agent

Run:

`python tools/chat.py`

You can then interact with the agent from the terminal.

Type `exit` or `quit` to stop.

### Start the Web Interface

Run:

`streamlit run app.py`

Then open the local Streamlit URL in a browser.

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

**Local Inference**

* Ollama

**Retrieval**

* ChromaDB
* Sentence Transformers

**Agent Architecture**

* Custom Python agent loop
* Structured tool calling
* Centralized tool executor

**Interface**

* Streamlit

**Testing & Evaluation**

* Python `unittest`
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
* Interactive Streamlit interface

The project intentionally does not attempt to implement every production-agent feature.

---

## Roadmap

Future iterations may explore:

* More sophisticated evaluation
* Additional controlled tools
* Persistent agent state
* More complex multi-step tasks
* LangGraph-based orchestration
* Cloud LLM integration
* Production-oriented optimization
* Deployment and scaling

The current implementation focuses on understanding and demonstrating the underlying agent architecture before introducing additional orchestration abstractions.

---

## Portfolio Context

This project is the second project in a three-project AI engineering portfolio:

### 01 — Local RAG System

Knowledge retrieval from a research document collection.

### 02 — Agentic AI System

LLM-driven tool selection, multi-tool orchestration, RAG integration, and evaluation.

### 03 — Deployed AI Application

A production-oriented application combining AI capabilities with deployment and user-facing infrastructure.

Together, the projects demonstrate a progression from:

**Retrieval → Agentic Systems → Deployment**

