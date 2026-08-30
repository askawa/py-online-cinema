from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.database import Base, create_database_engine
from app.models import Movie, Star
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


def test_seed_database_repairs_legacy_cast() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        seed_database(session)
        knives_out = session.scalar(select(Movie).where(Movie.name == "Knives Out"))
        daniel_craig = session.scalar(select(Star).where(Star.name == "Daniel Craig"))
        edward_norton = Star(name="Edward Norton")
        knives_out.stars.remove(daniel_craig)
        knives_out.stars.append(edward_norton)
        session.commit()

        seed_database(session)
        session.refresh(knives_out)

        assert [star.name for star in knives_out.stars] == ["Daniel Craig"]

    engine.dispose()
