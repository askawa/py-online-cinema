from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Movie
from app.schemas import MoviePage, MovieRead
from app.services.movie_service import (
    MovieFilters,
    MovieOrdering,
    get_movie_by_id,
    get_movie_page,
)

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get(
    "",
    response_model=MoviePage,
    summary="Browse the movie catalog",
    description="Return filtered and ordered movies with page metadata.",
)
def list_movies(
    session: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=50, description="Number of movies per page"),
    ] = 10,
    year: Annotated[
        int | None,
        Query(ge=1888, description="Return movies released in this year"),
    ] = None,
    min_imdb: Annotated[
        float | None,
        Query(ge=0, le=10, description="Minimum IMDb rating"),
    ] = None,
    max_imdb: Annotated[
        float | None,
        Query(ge=0, le=10, description="Maximum IMDb rating"),
    ] = None,
    genre: Annotated[
        str | None,
        Query(min_length=1, description="Genre name, case-insensitive"),
    ] = None,
    ordering: Annotated[
        MovieOrdering,
        Query(description="Field used to sort the result; '-' means descending"),
    ] = MovieOrdering.NAME,
) -> MoviePage:
    validate_imdb_range(min_imdb, max_imdb)
    movies, total = get_movie_page(
        session,
        page=page,
        page_size=page_size,
        filters=MovieFilters(
            year=year,
            min_imdb=min_imdb,
            max_imdb=max_imdb,
            genre=genre,
        ),
        ordering=ordering,
    )
    return build_movie_page(movies, total, page, page_size)


@router.get(
    "/search",
    response_model=MoviePage,
    summary="Search movies",
    description="Search by title, description, actor, or director.",
)
def search_movies(
    session: Annotated[Session, Depends(get_db)],
    q: Annotated[str, Query(min_length=2, description="Text to search for")],
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
) -> MoviePage:
    movies, total = get_movie_page(
        session,
        page=page,
        page_size=page_size,
        search=q,
    )
    return build_movie_page(movies, total, page, page_size)


def build_movie_page(
    movies: list[Movie],
    total: int,
    page: int,
    page_size: int,
) -> MoviePage:
    return MoviePage(
        items=movies,
        total=total,
        page=page,
        page_size=page_size,
        pages=ceil(total / page_size) if total else 0,
    )


def validate_imdb_range(min_imdb: float | None, max_imdb: float | None) -> None:
    if min_imdb is not None and max_imdb is not None and min_imdb > max_imdb:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="min_imdb cannot be greater than max_imdb",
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
