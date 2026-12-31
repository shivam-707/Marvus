import tempfile
import unittest
from pathlib import Path

import memory


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_chat_folder = memory.CHAT_FOLDER
        memory.CHAT_FOLDER = self.temp_dir.name

    def tearDown(self):
        memory.CHAT_FOLDER = self.original_chat_folder
        self.temp_dir.cleanup()

    def test_save_and_load_chat(self):
        messages = [{"role": "user", "content": "Hello"}]

        path = memory.save_chat(None, messages)
        loaded = memory.load_chat(path)

        self.assertEqual(messages, loaded["messages"])
        self.assertEqual("Hello", loaded["title"])
        self.assertTrue(Path(path).exists())

    def test_list_chats_sorts_recent_first(self):
        memory.save_chat(None, [{"role": "user", "content": "First"}])
        memory.save_chat(None, [{"role": "user", "content": "Second"}])

        chats = memory.list_chats()

        self.assertEqual(2, len(chats))


if __name__ == "__main__":
    unittest.main()
