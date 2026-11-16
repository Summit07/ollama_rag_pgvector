import unittest
from app.services.text_extractor import FileTextExtractor


class TestFileTextExtractor(unittest.TestCase):
    def test_extract_plain_text(self):
        sample = b"This is a test document with sample content."
        result = FileTextExtractor.extract(sample, "sample.txt")
        self.assertEqual(result, "This is a test document with sample content.")

    def test_extract_markdown(self):
        sample = b"# Header\n\nMarkdown content paragraph."
        result = FileTextExtractor.extract(sample, "notes.md")
        self.assertIn("# Header", result)
        self.assertIn("Markdown content paragraph.", result)

    def test_extract_unsupported_extension(self):
        sample = b"\x00\x01\x02"
        result = FileTextExtractor.extract(sample, "image.png")
        self.assertEqual(result, "")

    def test_extract_no_extension(self):
        sample = b"Some random bytes"
        result = FileTextExtractor.extract(sample, "filename_without_extension")
        self.assertEqual(result, "")


if __name__ == "__main__":
    unittest.main()
