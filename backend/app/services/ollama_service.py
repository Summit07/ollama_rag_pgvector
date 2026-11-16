import logging
from typing import List, Optional
import httpx
from app.core.config import settings
from app.core.exceptions import OllamaConnectionError, OllamaModelError

logger = logging.getLogger(__name__)


class OllamaService:
    """
    Client for interacting with local Ollama API.
    Handles embedding generation (embeddinggemma-2:270m) and chat completions (qwen3.5:4b).
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        embed_model: Optional[str] = None,
        text_model: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        self.base_url = (base_url or settings.OLLAMA_URL).rstrip("/")
        self.embed_model = embed_model or settings.OLLAMA_EMBED_MODEL
        self.text_model = text_model or settings.OLLAMA_TEXT_MODEL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT_SECONDS

    async def check_health(self) -> dict:
        """
        Check if Ollama is accessible and list installed models.
        """
        url = f"{self.base_url}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    models = [m.get("name", "") for m in data.get("models", [])]
                    has_embed = any(self.embed_model in m for m in models)
                    has_text = any(self.text_model in m for m in models)
                    return {
                        "online": True,
                        "models": models,
                        "embed_model_present": has_embed,
                        "text_model_present": has_text,
                    }
                return {"online": False, "status_code": response.status_code}
        except Exception as e:
            logger.warning(f"Ollama health check failed: {e}")
            return {"online": False, "error": str(e)}

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for a single string.
        """
        embeddings = await self.generate_embeddings([text])
        if not embeddings:
            raise OllamaModelError(f"No embedding returned for text using model {self.embed_model}")
        return embeddings[0]

    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts using the embeddinggemma-2:270m model.
        Uses /api/embed (batch) with fallback to /api/embeddings.
        """
        if not texts:
            return []

        # Try batch /api/embed endpoint first
        embed_url = f"{self.base_url}/api/embed"
        payload = {
            "model": self.embed_model,
            "input": texts,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(embed_url, json=payload)

                if response.status_code == 200:
                    data = response.json()
                    if "embeddings" in data and len(data["embeddings"]) == len(texts):
                        return data["embeddings"]

                # If /api/embed returned 404 (older Ollama), fall back to /api/embeddings per text
                if response.status_code == 404:
                    logger.info("/api/embed not found on Ollama, falling back to /api/embeddings")
                    return await self._fallback_single_embeddings(client, texts)

                if response.status_code == 400 or "not found" in response.text.lower():
                    raise OllamaModelError(
                        f"Embedding model '{self.embed_model}' not found in Ollama. "
                        f"Please run: ollama pull {self.embed_model}"
                    )

                response.raise_for_status()

        except httpx.ConnectError as e:
            logger.error(f"Cannot connect to Ollama at {self.base_url}: {e}")
            raise OllamaConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. Please ensure Ollama is running."
            )
        except (httpx.TimeoutException, httpx.RequestError) as e:
            logger.error(f"Ollama request error: {e}")
            raise OllamaConnectionError(f"Ollama embedding request failed: {e}")

        # Fallback if embeddings format was unexpected
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            return await self._fallback_single_embeddings(client, texts)

    async def _fallback_single_embeddings(
        self, client: httpx.AsyncClient, texts: List[str]
    ) -> List[List[float]]:
        """Fallback to generate embeddings one by one using legacy /api/embeddings."""
        url = f"{self.base_url}/api/embeddings"
        results: List[List[float]] = []

        for text in texts:
            response = await client.post(
                url,
                json={"model": self.embed_model, "prompt": text},
            )
            if response.status_code != 200:
                raise OllamaModelError(
                    f"Failed to generate embedding for chunk: {response.text}"
                )
            results.append(response.json().get("embedding", []))

        return results

    async def generate_chat_response(
        self,
        system_instructions: str,
        user_prompt: str,
    ) -> str:
        """
        Generate answer from LLM (qwen3.5:4b) given system instructions and context prompt.
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.text_model,
            "messages": [
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)

                if response.status_code == 400 or "not found" in response.text.lower():
                    raise OllamaModelError(
                        f"Text model '{self.text_model}' not found in Ollama. "
                        f"Please run: ollama pull {self.text_model}"
                    )

                response.raise_for_status()
                data = response.json()
                msg = data.get("message", {})
                content = msg.get("content", "")
                if not content and "thinking" in msg:
                    content = msg.get("thinking", "")
                return content.strip()

        except httpx.ConnectError as e:
            logger.error(f"Cannot connect to Ollama at {self.base_url}: {e}")
            raise OllamaConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. Please ensure Ollama is running."
            )
        except (httpx.TimeoutException, httpx.RequestError) as e:
            err_msg = str(e) or f"{type(e).__name__} (generation exceeded timeout of {self.timeout}s)"
            logger.error(f"Ollama chat request failed: {err_msg}")
            raise OllamaConnectionError(f"Ollama chat generation failed: {err_msg}")


ollama_service = OllamaService()
