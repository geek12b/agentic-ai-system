import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "agent_runs.jsonl"


def log_agent_run(
    user_message,
    answer,
    trace,
    iterations,
):
    """
    Append one completed agent run to the JSONL execution log.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_message": user_message,
        "answer": answer,
        "iterations": iterations,
        "trace": trace,
    }

    with LOG_FILE.open(
        "a",
        encoding="utf-8",
    ) as file:
        file.write(
            json.dumps(record, ensure_ascii=False)
            + "\n"
        )
