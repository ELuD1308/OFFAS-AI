"""Entrypoint: runs the FastAPI app with uvicorn using project settings."""

import uvicorn

from src.config.settings import settings


def run() -> None:
    uvicorn.run(
        "src.presentation.api:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    run()
