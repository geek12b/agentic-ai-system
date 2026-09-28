import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.agent import run_agent


def main():
    print("=" * 70)
    print("AI Agent")
    print("Type 'exit' or 'quit' to stop.")
    print("=" * 70)

    while True:
        try:
            user_message = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_message:
            continue

        if user_message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        answer = run_agent(user_message)

        print(f"\nAgent: {answer}")


if __name__ == "__main__":
    main()
