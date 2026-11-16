import io
import logging
from typing import BinaryIO, Union

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

logger = logging.getLogger(__name__)


class FileTextExtractor:
    """
    Service for extracting text from uploaded files.
    Direct equivalent of Laravel's App\\Services\\FileTextExtractor.
    """

    @classmethod
    def extract(cls, file_content: Union[bytes, BinaryIO], filename: str) -> str:
        """
        Extract text from file bytes or file-like object based on extension.
        """
        extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if extension == "pdf":
            return cls.extract_from_pdf(file_content)
        elif extension in ("txt", "md"):
            return cls.extract_from_text(file_content)
        else:
            logger.warning(f"Unsupported file extension: {extension}")
            return ""

    @classmethod
    def extract_from_pdf(cls, file_content: Union[bytes, BinaryIO]) -> str:
        """
        Extract text content from all pages of a PDF document.
        """
        if PdfReader is None:
            logger.error("pypdf is not installed. Please install dependencies from requirements.txt")
            return ""

        try:
            if isinstance(file_content, bytes):
                stream = io.BytesIO(file_content)
            else:
                stream = file_content

            reader = PdfReader(stream)
            extracted_pages: list[str] = []

            for page_index, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    extracted_pages.append(text.strip())

            full_text = "\n\n".join(extracted_pages).strip()
            return full_text
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}")
            return ""

    @classmethod
    def extract_from_text(cls, file_content: Union[bytes, BinaryIO]) -> str:
        """
        Extract text from a plain text or markdown file.
        """
        try:
            if isinstance(file_content, bytes):
                return file_content.decode("utf-8", errors="replace").strip()
            return file_content.read().decode("utf-8", errors="replace").strip()
        except Exception as e:
            logger.error(f"Failed to read text file: {e}")
            return ""
