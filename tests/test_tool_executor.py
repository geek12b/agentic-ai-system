import unittest
from datetime import datetime
from src.tool_executor import execute_tool


class TestToolExecutor(unittest.TestCase):

    def test_calculator_execution(self):
        result = execute_tool(
            "calculator",
            {"expression": "10 + 5"},
        )

        self.assertEqual(result, "15")

    def test_time_execution(self):
        result = execute_tool(
            "get_time",
            {"timezone": "UTC"},
        )

        parsed_time = datetime.strptime(
            result,
            "%Y-%m-%d %H:%M:%S",
        )

        self.assertIsNotNone(parsed_time)

    def test_unknown_tool(self):
        result = execute_tool(
            "does_not_exist",
            {},
        )

        self.assertTrue(
            result.startswith("Tool error:")
        )


if __name__ == "__main__":
    unittest.main()
