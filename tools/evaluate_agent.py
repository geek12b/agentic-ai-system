import sys
import re
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.agent import run_agent

TEST_CASES = [
    {
        "name": "Math",
        "prompt": "What is 347 * 29?",
        "expected_tools": {"calculator"},
        "required_answer_terms": ["10063"],
    },
    {
        "name": "Time",
        "prompt": "What time is it currently in Tokyo?",
        "expected_tools": {"get_time"},
        "answer_validator": "time",
    },
    {
        "name": "Research",
        "prompt": (
            "What does the research literature say about generating "
            "synthetic OCT-A blood vessel maps from fundus images?"
        ),
        "expected_tools": {"search_research"},
        "required_answer_terms": [
            "synthetic",
            "OCT-A",
            "fundus",
        ],
    },
    {
        "name": "Math + Time",
        "prompt": (
            "Calculate 125 * 48 and tell me the current time "
            "in San Francisco."
        ),
        "expected_tools": {"calculator", "get_time"},
        "required_answer_terms": [
            "6000",
            "San Francisco",
        ],
        "answer_validator": "time",
    },
    {
        "name": "Research + Math + Time",
        "prompt": (
            "Search the research papers for information about synthetic "
            "OCT-A generation from fundus images, calculate 125 * 48, "
            "and tell me the current time in San Francisco."
        ),
        "expected_tools": {
            "search_research",
            "calculator",
            "get_time",
        },
        "required_answer_terms": [
            "synthetic",
            "OCT-A",
            "fundus",
            "6000",
            "San Francisco",
        ],
        "answer_validator": "time",
    },
    {
        "name": "Unsupported Request",
        "prompt": (
            "Write me a short poem about a robot exploring the moon."
        ),
        "expected_tools": set(),
        "required_answer_terms": [
            "robot",
            "moon",
        ],
    },
]


def normalize_answer(text):
    """
    Normalize text for simple deterministic comparisons.
    Numeric formatting such as:
        10063
        10,063

    is treated as equivalent.
    """
    return text.lower().replace(",", "")


def check_tool_selection(trace, expected_tools):
    actual_tools = {
        item["tool"]
        for item in trace
    }
    return actual_tools == expected_tools, actual_tools


def check_tool_execution(trace):
    """
    Determine whether all tool operations were ultimately successful.
    A temporary tool error is allowed if the agent recovers by retrying
    the tool successfully.
    Example:

        get_time -> error -> get_time -> success

    counts as PASS.

    An unrecovered error counts as FAIL.
    """

    if not trace:
        return True

    error_prefixes = (
        "Tool error:",
        "Calculator error:",
        "Time tool error:",
        "Research search error:",
        "Tool argument error:",
        "Tool execution error:",
    )

    for tool_name in {
        item["tool"]
        for item in trace
    }:
        tool_results = [
            item["result"]
            for item in trace
            if item["tool"] == tool_name
        ]

        if not tool_results:
            return False

        final_result = tool_results[-1]

        if (
            isinstance(final_result, str)
            and final_result.startswith(error_prefixes)
        ):
            return False

    return True


def check_answer_terms(answer, required_terms):
    normalized_answer = normalize_answer(answer)
    missing_terms = []
    for term in required_terms:
        normalized_term = normalize_answer(term)

        if normalized_term not in normalized_answer:
            missing_terms.append(term)

    return len(missing_terms) == 0, missing_terms


def check_time_answer(answer, trace):
    """
    Verify that the final answer represents the time returned
    by the final successful get_time call.
    The date is NOT required because the user asked for the time,
    not necessarily the date.

    Accepted examples for a tool result of:

        2026-09-28 09:03:51

    include:

        09:03
        09:03:51
        9:03 AM
        9:03:51 AM
    """

    time_results = [
        item["result"]
        for item in trace
        if item["tool"] == "get_time"
    ]

    if not time_results:
        return False, "No get_time result found"

    # Use the final successful result.
    successful_results = [
        result
        for result in time_results
        if isinstance(result, str)
        and not result.startswith(
            (
                "Tool error:",
                "Time tool error:",
                "Tool execution error:",
                "Tool argument error:",
            )
        )
    ]

    if not successful_results:
        return False, "No successful get_time result found"

    tool_time = successful_results[-1]

    try:
        tool_datetime = datetime.strptime(
            tool_time,
            "%Y-%m-%d %H:%M:%S",
        )
    except ValueError:
        return False, f"Could not parse tool time: {tool_time}"

    answer_lower = answer.lower()

    # ---------------------------------------------------------
    # Time validation
    # ---------------------------------------------------------

    hour_24 = tool_datetime.hour
    minute = tool_datetime.minute
    second = tool_datetime.second

    hour_12 = tool_datetime.strftime("%I").lstrip("0")
    am_pm = tool_datetime.strftime("%p").lower()

    # 12-hour format.
    #
    # Accept:
    #
    #   9:03 AM
    #   9:03:51 AM
    #
    time_12_pattern = (
        rf"\b{hour_12}:{minute:02d}"
        rf"(?::{second:02d})?"
        rf"\s*{am_pm}\b"
    )

    # 24-hour format.
    #
    # Accept:
    #
    #   09:03
    #   09:03:51
    #
    time_24_pattern = (
        rf"\b{hour_24:02d}:{minute:02d}"
        rf"(?::{second:02d})?\b"
    )

    time_found = (
        re.search(time_12_pattern, answer_lower)
        or re.search(time_24_pattern, answer_lower)
    )

    if not time_found:
        return False, (
            "Tool-generated time was not represented "
            "in the final answer"
        )

    return True, None


def check_answer(answer, test_case, trace):
    required_terms = test_case.get(
        "required_answer_terms",
        [],
    )
    terms_passed, missing_terms = check_answer_terms(
        answer,
        required_terms,
    )

    if not terms_passed:
        return False, f"Missing answer terms: {missing_terms}"

    validator = test_case.get("answer_validator")

    if validator == "time":
        time_passed, error = check_time_answer(
            answer,
            trace,
        )

        if not time_passed:
            return False, error

    return True, None


def evaluate_case(test_case):
    print("=" * 70)
    print(f"Test: {test_case['name']}")
    print(f"Prompt: {test_case['prompt']}")
    print()
    result = run_agent(
        test_case["prompt"],
        return_trace=True,
    )

    trace = result["trace"]
    answer = result["answer"]

    tool_selection_passed, actual_tools = check_tool_selection(
        trace,
        test_case["expected_tools"],
    )

    tool_execution_passed = check_tool_execution(trace)

    answer_passed, answer_error = check_answer(
        answer,
        test_case,
        trace,
    )

    task_success = (
        tool_execution_passed
        and answer_passed
    )

    print(f"Expected tools: {sorted(test_case['expected_tools'])}")
    print(f"Actual tools:   {sorted(actual_tools)}")

    print(
        "Tool selection: "
        f"{'PASS' if tool_selection_passed else 'FAIL'}"
    )

    print(
        "Tool execution: "
        f"{'PASS' if tool_execution_passed else 'FAIL'}"
    )

    print(
        "Task success:   "
        f"{'PASS' if task_success else 'FAIL'}"
    )

    if answer_error:
        print(f"Answer check:   {answer_error}")

    print()
    print("Final answer:")
    print(answer)
    print()

    return {
        "tool_selection": tool_selection_passed,
        "tool_execution": tool_execution_passed,
        "task_success": task_success,
    }


def main():
    total_count = len(TEST_CASES)
    tool_selection_passed = 0
    tool_execution_passed = 0
    task_success_passed = 0
    for test_case in TEST_CASES:
        result = evaluate_case(test_case)

        if result["tool_selection"]:
            tool_selection_passed += 1

        if result["tool_execution"]:
            tool_execution_passed += 1

        if result["task_success"]:
            task_success_passed += 1

    print("=" * 70)
    print("Evaluation summary")
    print("=" * 70)

    print(
        f"Tool-selection accuracy: "
        f"{tool_selection_passed}/{total_count} "
        f"({tool_selection_passed / total_count:.1%})"
    )

    print(
        f"Tool-execution success:   "
        f"{tool_execution_passed}/{total_count} "
        f"({tool_execution_passed / total_count:.1%})"
    )

    print(
        f"Task-success rate:        "
        f"{task_success_passed}/{total_count} "
        f"({task_success_passed / total_count:.1%})"
    )


if __name__ == "__main__":
    main()
