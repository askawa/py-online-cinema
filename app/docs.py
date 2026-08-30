import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.config import settings

security = HTTPBasic()


def verify_docs_credentials(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
) -> None:
    username_is_valid = secrets.compare_digest(
        credentials.username.encode(),
        settings.docs_username.encode(),
    )
    password_is_valid = secrets.compare_digest(
        credentials.password.encode(),
        settings.docs_password.encode(),
    )
    if not (username_is_valid and password_is_valid):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid documentation credentials",
            headers={"WWW-Authenticate": "Basic"},
        )


def swagger_ui(_: Annotated[None, Depends(verify_docs_credentials)]) -> HTMLResponse:
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Online Cinema API documentation",
    )


def openapi_schema(
    request: Request,
    _: Annotated[None, Depends(verify_docs_credentials)],
) -> JSONResponse:
    schema = get_openapi(
        title=request.app.title,
        version=request.app.version,
        description=request.app.description,
        routes=request.app.routes,
    )
    return JSONResponse(schema)

