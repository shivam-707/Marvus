import unittest
from unittest.mock import patch

import rag


class RagTests(unittest.TestCase):
    def test_cosine_similarity_identical_vectors(self):
        similarity = rag.cosine_similarity([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(1.0, similarity)

    def test_cosine_similarity_orthogonal_vectors(self):
        similarity = rag.cosine_similarity([1, 0], [0, 1])
        self.assertAlmostEqual(0.0, similarity)

    def test_chunk_document(self):
        document = {"source": "policy.txt", "text": "First section\n\nSecond section\n\n"}

        chunks = rag.chunk_document(document)

        self.assertEqual(2, len(chunks))
        self.assertEqual("First section", chunks[0]["text"])
        self.assertEqual("Second section", chunks[1]["text"])
        self.assertEqual("policy.txt", chunks[0]["source"])


if __name__ == "__main__":
    unittest.main()
