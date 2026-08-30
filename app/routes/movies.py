from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Movie
from app.schemas import MoviePage, MovieRead
from app.services.movie_service import get_movie_by_id, get_movie_page

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get(
    "",
    response_model=MoviePage,
    summary="Browse the movie catalog",
    description="Return movies in alphabetical order with page metadata.",
)
def list_movies(
    session: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=50, description="Number of movies per page"),
    ] = 10,
) -> MoviePage:
    movies, total = get_movie_page(session, page=page, page_size=page_size)
    return MoviePage(
        items=movies,
        total=total,
        page=page,
        page_size=page_size,
        pages=ceil(total / page_size) if total else 0,
    )


@router.get(
    "/{movie_id}",
    response_model=MovieRead,
    summary="View movie details",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Movie not found"}},
)
def retrieve_movie(
    movie_id: Annotated[int, Path(ge=1, description="Movie database identifier")],
    session: Annotated[Session, Depends(get_db)],
) -> Movie:
    movie = get_movie_by_id(session, movie_id)
    if movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found",
        )
    return movie
