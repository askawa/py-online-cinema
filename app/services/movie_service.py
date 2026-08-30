from dataclasses import dataclass
from enum import StrEnum

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import Director, Genre, Movie, Star


class MovieOrdering(StrEnum):
    NAME = "name"
    PRICE = "price"
    PRICE_DESC = "-price"
    YEAR = "year"
    YEAR_DESC = "-year"
    IMDB = "imdb"
    IMDB_DESC = "-imdb"
    POPULARITY = "popularity"
    POPULARITY_DESC = "-popularity"


@dataclass(frozen=True)
class MovieFilters:
    year: int | None = None
    min_imdb: float | None = None
    max_imdb: float | None = None
    genre: str | None = None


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
    filters: MovieFilters | None = None,
    search: str | None = None,
    ordering: MovieOrdering = MovieOrdering.NAME,
) -> tuple[list[Movie], int]:
    conditions = build_movie_conditions(filters or MovieFilters(), search)
    total = session.scalar(select(func.count(Movie.id)).where(*conditions)) or 0
    ordering_expression = {
        MovieOrdering.NAME: Movie.name.asc(),
        MovieOrdering.PRICE: Movie.price.asc(),
        MovieOrdering.PRICE_DESC: Movie.price.desc(),
        MovieOrdering.YEAR: Movie.year.asc(),
        MovieOrdering.YEAR_DESC: Movie.year.desc(),
        MovieOrdering.IMDB: Movie.imdb.asc(),
        MovieOrdering.IMDB_DESC: Movie.imdb.desc(),
        MovieOrdering.POPULARITY: Movie.votes.asc(),
        MovieOrdering.POPULARITY_DESC: Movie.votes.desc(),
    }[ordering]
    statement = (
        select(Movie)
        .where(*conditions)
        .options(*movie_load_options())
        .order_by(ordering_expression, Movie.id.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(session.scalars(statement).all()), total


def build_movie_conditions(
    filters: MovieFilters,
    search: str | None = None,
) -> list:
    conditions = []
    if filters.year is not None:
        conditions.append(Movie.year == filters.year)
    if filters.min_imdb is not None:
        conditions.append(Movie.imdb >= filters.min_imdb)
    if filters.max_imdb is not None:
        conditions.append(Movie.imdb <= filters.max_imdb)
    if filters.genre:
        genre_name = filters.genre.strip().lower()
        conditions.append(
            Movie.genres.any(func.lower(Genre.name) == genre_name),
        )
    if search:
        term = search.strip().lower()
        pattern = f"%{term}%"
        conditions.append(
            or_(
                func.lower(Movie.name).like(pattern),
                func.lower(Movie.description).like(pattern),
                Movie.stars.any(func.lower(Star.name).like(pattern)),
                Movie.directors.any(func.lower(Director.name).like(pattern)),
            )
        )
    return conditions


def get_movie_by_id(session: Session, movie_id: int) -> Movie | None:
    statement = (
        select(Movie)
        .where(Movie.id == movie_id)
        .options(*movie_load_options())
    )
    return session.scalar(statement)
