from typing import Any

try:
    from fastapi import Request
    from fastapi.responses import JSONResponse
except ImportError:
    Request = Any
    JSONResponse = Any


class AppException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class OllamaConnectionError(AppException):
    def __init__(self, message: str = "Unable to connect to Ollama service. Please ensure Ollama is running."):
        super().__init__(message=message, status_code=503)


class OllamaModelError(AppException):
    def __init__(self, message: str = "Required model not found in Ollama."):
        super().__init__(message=message, status_code=502)


class DocumentProcessingError(AppException):
    def __init__(self, message: str = "Error processing document."):
        super().__init__(message=message, status_code=422)


async def app_exception_handler(request: Any, exc: AppException):
    if JSONResponse is not Any:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.message, "detail": exc.message},
        )
    return {"message": exc.message, "status_code": exc.status_code}
