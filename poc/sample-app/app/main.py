"""Sample API deployed by the platform POC golden path."""

import os
import platform

from fastapi import FastAPI

app = FastAPI(title="sample-api", version=os.getenv("APP_VERSION", "0.1.0"))


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
def readyz() -> dict:
    return {"status": "ready"}


@app.get("/")
def index() -> dict:
    return {
        "service": "sample-api",
        "environment": os.getenv("APP_ENV", "local"),
        "version": app.version,
        "python": platform.python_version(),
    }
