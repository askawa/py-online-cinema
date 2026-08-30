from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.database import Base, create_database_engine
from app.models import Movie
from app.seed import seed_database


def test_seed_database_is_idempotent() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        seed_database(session)
        seed_database(session)
        movie_count = session.scalar(select(func.count(Movie.id)))

    assert movie_count == 8
    engine.dispose()


def test_database_engine_factory_supports_sqlite() -> None:
    engine = create_database_engine("sqlite://")

    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT 1").scalar_one() == 1

    engine.dispose()

