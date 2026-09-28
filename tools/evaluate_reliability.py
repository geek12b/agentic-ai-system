import sys
import re
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.agent import run_agent

NUM_RUNS = 10
REPORT_DIR = PROJECT_ROOT / "logs"
REPORT_FILE = REPORT_DIR / "evaluation_results.json"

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
        "expected_tools": {
            "calculator",
            "get_time",
        },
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
    return text.lower().replace(",", "")


def check_tool_selection(trace, expected_tools):
    actual_tools = {
        item["tool"]
        for item in trace
    }
    return actual_tools == expected_tools, actual_tools


def check_tool_execution(trace):
    """
    Temporary tool errors are allowed if the agent later succeeds
    on that tool. An unrecovered final error counts as FAIL.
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

    for tool_name in {item["tool"] for item in trace}:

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
    """
    time_results = [
        item["result"]
        for item in trace
        if item["tool"] == "get_time"
    ]
    if not time_results:
        return False, "No get_time result found"

    successful_results = [
        result
        for result in time_results
        if (
            isinstance(result, str)
            and not result.startswith(
                (
                    "Tool error:",
                    "Time tool error:",
                    "Tool execution error:",
                    "Tool argument error:",
                )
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

    hour_24 = tool_datetime.hour
    minute = tool_datetime.minute
    second = tool_datetime.second

    hour_12 = tool_datetime.strftime("%I").lstrip("0")
    am_pm = tool_datetime.strftime("%p").lower()

    time_12_pattern = (
        rf"\b0?{hour_12}:{minute:02d}"
        rf"(?::{second:02d})?"
        rf"\s*{am_pm}\b"
    )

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

    return {
        "tool_selection": tool_selection_passed,
        "tool_execution": tool_execution_passed,
        "task_success": task_success,
        "actual_tools": actual_tools,
        "answer_error": answer_error,
        "answer": answer,
    }


def save_results(
    total_cases,
    total_evaluations,
    overall_tool_selection,
    overall_tool_execution,
    overall_task_success,
    per_test_results,
    failures,
):
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    results = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "test_cases": total_cases,
        "runs_per_test": NUM_RUNS,
        "total_evaluations": total_evaluations,
        "tool_selection": {
            "passed": overall_tool_selection,
            "total": total_evaluations,
            "accuracy": (
                overall_tool_selection / total_evaluations
                if total_evaluations
                else 0
            ),
        },
        "tool_execution": {
            "passed": overall_tool_execution,
            "total": total_evaluations,
            "success_rate": (
                overall_tool_execution / total_evaluations
                if total_evaluations
                else 0
            ),
        },
        "task_success": {
            "passed": overall_task_success,
            "total": total_evaluations,
            "success_rate": (
                overall_task_success / total_evaluations
                if total_evaluations
                else 0
            ),
        },
        "per_test": {
            name: dict(results)
            for name, results in per_test_results.items()
        },
        "failures": failures,
    }

    with REPORT_FILE.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            results,
            file,
            indent=2,
            ensure_ascii=False,
        )


def main():

    total_cases = len(TEST_CASES)
    total_evaluations = total_cases * NUM_RUNS

    overall_tool_selection = 0
    overall_tool_execution = 0
    overall_task_success = 0

    per_test_results = defaultdict(
        lambda: {
            "tool_selection": 0,
            "tool_execution": 0,
            "task_success": 0,
        }
    )

    failures = []

    print("=" * 70)
    print("Agent Reliability Evaluation")
    print("=" * 70)

    print(f"Test cases:       {total_cases}")
    print(f"Runs per test:    {NUM_RUNS}")
    print(f"Total evaluations: {total_evaluations}")
    print()

    for run_number in range(1, NUM_RUNS + 1):

        print("-" * 70)
        print(f"RUN {run_number}/{NUM_RUNS}")
        print("-" * 70)

        for test_case in TEST_CASES:

            name = test_case["name"]

            print(f"\n{name}")

            result = evaluate_case(test_case)

            if result["tool_selection"]:
                overall_tool_selection += 1
                per_test_results[name]["tool_selection"] += 1

            if result["tool_execution"]:
                overall_tool_execution += 1
                per_test_results[name]["tool_execution"] += 1

            if result["task_success"]:
                overall_task_success += 1
                per_test_results[name]["task_success"] += 1

            status = (
                "PASS"
                if result["task_success"]
                else "FAIL"
            )

            print(f"Task success: {status}")

            if not result["task_success"]:

                failure = {
                    "run": run_number,
                    "test": name,
                    "tool_selection": result["tool_selection"],
                    "tool_execution": result["tool_execution"],
                    "answer_error": result["answer_error"],
                    "actual_tools": sorted(
                        result["actual_tools"]
                    ),
                    "answer": result["answer"],
                }

                failures.append(failure)

    print()
    print("=" * 70)
    print("Overall Reliability")
    print("=" * 70)

    print(
        f"Tool-selection accuracy: "
        f"{overall_tool_selection}/{total_evaluations} "
        f"({overall_tool_selection / total_evaluations:.1%})"
    )

    print(
        f"Tool-execution success:   "
        f"{overall_tool_execution}/{total_evaluations} "
        f"({overall_tool_execution / total_evaluations:.1%})"
    )

    print(
        f"Task-success rate:        "
        f"{overall_task_success}/{total_evaluations} "
        f"({overall_task_success / total_evaluations:.1%})"
    )

    print()
    print("=" * 70)
    print("Per-Test Reliability")
    print("=" * 70)

    for test_case in TEST_CASES:

        name = test_case["name"]
        results = per_test_results[name]

        print()
        print(name)

        print(
            f"  Tool selection: "
            f"{results['tool_selection']}/{NUM_RUNS} "
            f"({results['tool_selection'] / NUM_RUNS:.1%})"
        )

        print(
            f"  Tool execution: "
            f"{results['tool_execution']}/{NUM_RUNS} "
            f"({results['tool_execution'] / NUM_RUNS:.1%})"
        )

        print(
            f"  Task success:   "
            f"{results['task_success']}/{NUM_RUNS} "
            f"({results['task_success'] / NUM_RUNS:.1%})"
        )

    if failures:

        print()
        print("=" * 70)
        print("Failures")
        print("=" * 70)

        for failure in failures:

            print()
            print(
                f"Run {failure['run']} - "
                f"{failure['test']}"
            )

            print(
                f"Tool selection: "
                f"{'PASS' if failure['tool_selection'] else 'FAIL'}"
            )

            print(
                f"Tool execution: "
                f"{'PASS' if failure['tool_execution'] else 'FAIL'}"
            )

            print(
                f"Actual tools: "
                f"{failure['actual_tools']}"
            )

            if failure["answer_error"]:
                print(
                    f"Answer error: "
                    f"{failure['answer_error']}"
                )

            print(
                f"Answer: "
                f"{failure['answer']}"
            )

    else:

        print()
        print("=" * 70)
        print("No failures detected.")
        print("=" * 70)

    save_results(
        total_cases=total_cases,
        total_evaluations=total_evaluations,
        overall_tool_selection=overall_tool_selection,
        overall_tool_execution=overall_tool_execution,
        overall_task_success=overall_task_success,
        per_test_results=per_test_results,
        failures=failures,
    )

    print()
    print(f"Results saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()
