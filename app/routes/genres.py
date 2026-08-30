from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes.movies import build_movie_page
from app.schemas import GenreWithMovieCount, MoviePage
from app.services.genre_service import get_genre_by_id, get_genres_with_movie_counts
from app.services.movie_service import MovieFilters, get_movie_page

router = APIRouter(prefix="/genres", tags=["Genres"])


@router.get(
    "",
    response_model=list[GenreWithMovieCount],
    summary="List genres",
    description="Return every genre with the number of related movies.",
)
def list_genres(
    session: Annotated[Session, Depends(get_db)],
) -> list[GenreWithMovieCount]:
    return [
        GenreWithMovieCount.model_validate(row)
        for row in get_genres_with_movie_counts(session)
    ]


@router.get(
    "/{genre_id}/movies",
    response_model=MoviePage,
    summary="Browse movies in a genre",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Genre not found"}},
)
def list_genre_movies(
    genre_id: Annotated[int, Path(ge=1, description="Genre database identifier")],
    session: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
) -> MoviePage:
    genre = get_genre_by_id(session, genre_id)
    if genre is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Genre not found",
        )
    movies, total = get_movie_page(
        session,
        page=page,
        page_size=page_size,
        filters=MovieFilters(genre=genre.name),
    )
    return build_movie_page(movies, total, page, page_size)

