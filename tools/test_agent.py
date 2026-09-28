import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.agent import run_agent
answer = run_agent("What is 347 * 29?")
print()
print("Final answer:")
print(answer)
