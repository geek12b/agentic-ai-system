import unittest
from tools.calculator import calculator


class TestCalculator(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(
            calculator("10 + 5"),
            "15",
        )

    def test_multiplication(self):
        self.assertEqual(
            calculator("347 * 29"),
            "10063",
        )

    def test_parentheses(self):
        self.assertEqual(
            calculator("(100 + 50) / 2"),
            "75.0",
        )

    def test_power(self):
        self.assertEqual(
            calculator("2 ** 10"),
            "1024",
        )

    def test_rejects_function_calls(self):
        result = calculator(
            '__import__("os").system("whoami")'
        )

        self.assertTrue(
            result.startswith("Calculator error:")
        )


if __name__ == "__main__":
    unittest.main()
