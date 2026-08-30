from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Movie


def movie_load_options():
    return (
        selectinload(Movie.certification),
        selectinload(Movie.genres),
        selectinload(Movie.stars),
        selectinload(Movie.directors),
    )


def get_movie_page(
    session: Session,
    *,
    page: int,
    page_size: int,
) -> tuple[list[Movie], int]:
    total = session.scalar(select(func.count(Movie.id))) or 0
    statement = (
        select(Movie)
        .options(*movie_load_options())
        .order_by(Movie.name.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(session.scalars(statement).all()), total


def get_movie_by_id(session: Session, movie_id: int) -> Movie | None:
    statement = (
        select(Movie)
        .where(Movie.id == movie_id)
        .options(*movie_load_options())
    )
    return session.scalar(statement)

