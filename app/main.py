from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, SessionLocal, engine
from app.docs import openapi_schema, swagger_ui
from app.routes.genres import router as genres_router
from app.routes.movies import router as movies_router
from app.seed import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_database(session)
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
app.include_router(movies_router, prefix="/api/v1")
app.include_router(genres_router, prefix="/api/v1")


@app.get("/health", tags=["System"], summary="Check service health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
