class TextChunker:
    """
    Splits text into smaller, overlapping chunks.
    Direct equivalent of Laravel's App\\Services\\TextChunker.
    """

    @staticmethod
    def chunk(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
        """
        Split text into overlapping chunks using sliding window.

        :param text: Input string.
        :param chunk_size: Maximum character length per chunk (default: 1000).
        :param overlap: Character overlap between consecutive chunks (default: 200).
        :return: List of non-empty string chunks.
        """
        if not text:
            return []

        chunks: list[str] = []
        length = len(text)
        start = 0
        step = chunk_size - overlap

        if step <= 0:
            step = chunk_size

        while start < length:
            chunk = text[start : start + chunk_size].strip()
            if chunk:
                chunks.append(chunk)
            start += step

        return chunks

    # Alias to match PHP method name
    @classmethod
    def chunker(cls, text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
        return cls.chunk(text, chunk_size=chunk_size, overlap=overlap)
