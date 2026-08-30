from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.docs import openapi_schema, swagger_ui


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Online Cinema API",
    version="0.1.0",
    description="A compact API for browsing and searching an online movie catalog.",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)

app.add_api_route("/docs", swagger_ui, include_in_schema=False)
app.add_api_route("/openapi.json", openapi_schema, include_in_schema=False)


@app.get("/health", tags=["System"], summary="Check service health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

