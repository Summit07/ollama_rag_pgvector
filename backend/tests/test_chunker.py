import unittest
from app.services.text_chunker import TextChunker


class TestTextChunker(unittest.TestCase):
    def test_chunker_empty_string(self):
        self.assertEqual(TextChunker.chunk(""), [])
        self.assertEqual(TextChunker.chunk("   "), [])

    def test_chunker_short_text(self):
        text = "Hello world, this is a short test."
        chunks = TextChunker.chunk(text, chunk_size=1000, overlap=200)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0], text)

    def test_chunker_sliding_window_overlap(self):
        text = "0123456789" * 10  # 100 characters
        chunk_size = 40
        overlap = 10

        chunks = TextChunker.chunk(text, chunk_size=chunk_size, overlap=overlap)
        self.assertGreaterEqual(len(chunks), 3)

        # First chunk should have length 40
        self.assertEqual(len(chunks[0]), 40)
        self.assertEqual(chunks[0], text[0:40])
        # Second chunk starts at index 30 (40 - 10)
        self.assertEqual(chunks[1], text[30:70])
        # Third chunk starts at index 60
        self.assertEqual(chunks[2], text[60:100])

    def test_chunker_alias_compatibility(self):
        text = "Sample sentence for chunker alias."
        res1 = TextChunker.chunk(text)
        res2 = TextChunker.chunker(text)
        self.assertEqual(res1, res2)

    def test_chunker_multibyte_unicode(self):
        # Multibyte emoji and unicode characters
        text = "🔥 Rocket launch! " * 50
        chunks = TextChunker.chunk(text, chunk_size=100, overlap=20)
        self.assertTrue(len(chunks) > 1)
        for chunk in chunks:
            self.assertTrue(len(chunk) <= 100)


if __name__ == "__main__":
    unittest.main()
