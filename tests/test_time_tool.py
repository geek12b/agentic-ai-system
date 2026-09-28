import unittest
from datetime import datetime
from tools.time_tool import get_time


class TestTimeTool(unittest.TestCase):

    def test_valid_timezone(self):
        result = get_time("UTC")

        parsed_time = datetime.strptime(
            result,
            "%Y-%m-%d %H:%M:%S",
        )

        self.assertIsNotNone(parsed_time)

    def test_invalid_timezone(self):
        result = get_time("Not/A/Real/Timezone")

        self.assertTrue(
            result.startswith("Time tool error:")
        )


if __name__ == "__main__":
    unittest.main()
