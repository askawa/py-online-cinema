from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Genre, movie_genres


def get_genres_with_movie_counts(session: Session):
    statement = (
        select(
            Genre.id,
            Genre.name,
            func.count(movie_genres.c.movie_id).label("movie_count"),
        )
        .outerjoin(movie_genres, Genre.id == movie_genres.c.genre_id)
        .group_by(Genre.id, Genre.name)
        .order_by(Genre.name.asc())
    )
    return session.execute(statement).mappings().all()


def get_genre_by_id(session: Session, genre_id: int) -> Genre | None:
    return session.get(Genre, genre_id)

