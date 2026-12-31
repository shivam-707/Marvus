import unittest
from types import SimpleNamespace
from unittest.mock import patch

import tools


class ToolTests(unittest.TestCase):
    @patch("tools.requests.get")
    def test_get_city_weather(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.text = "Shimla: 12 C"

        result = tools.get_city_weather("Shimla")

        self.assertEqual("Shimla: 12 C", result)
        mock_get.assert_called_once_with(
            "https://wttr.in/Shimla?format=3",
            timeout=10,
        )

    @patch("tools.search")
    def test_search_knowledge_base_formats_sources(self, mock_search):
        mock_search.return_value = [
            {
                "source": "leave_policy.txt",
                "chunk_id": 2,
                "text": "Annual leave policy.",
                "score": 0.91,
            }
        ]

        result = tools.search_knowledge_base("annual leave")

        self.assertIn("[leave_policy.txt #2]", result)
        self.assertIn("Annual leave policy.", result)


if __name__ == "__main__":
    unittest.main()
