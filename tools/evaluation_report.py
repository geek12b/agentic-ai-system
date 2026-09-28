import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_FILE = PROJECT_ROOT / "logs" / "evaluation_results.json"


def print_evaluation_report(results):
    total_evaluations = results["total_evaluations"]
    tool_selection = results["tool_selection"]
    tool_execution = results["tool_execution"]
    task_success = results["task_success"]

    print()
    print("=" * 60)
    print("AI AGENT EVALUATION REPORT")
    print("=" * 60)

    print(
        f"Test cases:               "
        f"{results['test_cases']}"
    )

    print(
        f"Runs per test:            "
        f"{results['runs_per_test']}"
    )

    print(
        f"Total evaluations:        "
        f"{total_evaluations}"
    )

    print(
        f"Tool-selection accuracy:  "
        f"{tool_selection['passed']}/{tool_selection['total']} "
        f"({tool_selection['accuracy']:.1%})"
    )

    print(
        f"Tool-execution success:   "
        f"{tool_execution['passed']}/{tool_execution['total']} "
        f"({tool_execution['success_rate']:.1%})"
    )

    print(
        f"Task-success rate:        "
        f"{task_success['passed']}/{task_success['total']} "
        f"({task_success['success_rate']:.1%})"
    )

    print("=" * 60)

    if results["failures"]:
        print()
        print(
            f"Failures recorded: "
            f"{len(results['failures'])}"
        )
    else:
        print()
        print("No failures recorded.")

    print("=" * 60)


def main():
    if not REPORT_FILE.exists():
        print(
            "No evaluation results found."
        )
        print(
            "Run this first:"
        )
        print(
            "python tools/evaluate_reliability.py"
        )
        return

    with REPORT_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        results = json.load(file)

    print_evaluation_report(results)


if __name__ == "__main__":
    main()
