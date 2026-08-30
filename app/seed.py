from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Certification, Director, Genre, Movie, Star


def seed_database(session: Session) -> None:
    if session.scalar(select(func.count(Movie.id))):
        return

    certifications = {
        name: Certification(name=name) for name in ("PG", "PG-13", "R")
    }
    genres = {
        name: Genre(name=name)
        for name in (
            "Action",
            "Animation",
            "Comedy",
            "Drama",
            "Fantasy",
            "Mystery",
            "Sci-Fi",
            "Thriller",
        )
    }
    directors = {
        name: Director(name=name)
        for name in (
            "Bong Joon Ho",
            "Christopher Nolan",
            "Damien Chazelle",
            "Denis Villeneuve",
            "Hayao Miyazaki",
            "Lana Wachowski",
            "Rian Johnson",
            "Wes Anderson",
        )
    }
    stars = {
        name: Star(name=name)
        for name in (
            "Amy Adams",
            "Edward Norton",
            "J.K. Simmons",
            "Keanu Reeves",
            "Leonardo DiCaprio",
            "Ralph Fiennes",
            "Song Kang-ho",
            "Tony Leung Chiu-wai",
        )
    }

    movie_data = (
        {
            "name": "Inception",
            "year": 2010,
            "time": 148,
            "imdb": 8.8,
            "votes": 2_600_000,
            "meta_score": 74.0,
            "gross": Decimal("839000000.00"),
            "description": "A skilled thief enters dreams to plant an idea.",
            "price": Decimal("8.99"),
            "certification": "PG-13",
            "genres": ("Action", "Sci-Fi"),
            "directors": ("Christopher Nolan",),
            "stars": ("Leonardo DiCaprio",),
        },
        {
            "name": "The Matrix",
            "year": 1999,
            "time": 136,
            "imdb": 8.7,
            "votes": 2_100_000,
            "meta_score": 73.0,
            "gross": Decimal("467000000.00"),
            "description": "A hacker discovers the simulated nature of reality.",
            "price": Decimal("6.99"),
            "certification": "R",
            "genres": ("Action", "Sci-Fi"),
            "directors": ("Lana Wachowski",),
            "stars": ("Keanu Reeves",),
        },
        {
            "name": "Parasite",
            "year": 2019,
            "time": 132,
            "imdb": 8.5,
            "votes": 1_000_000,
            "meta_score": 96.0,
            "gross": Decimal("263000000.00"),
            "description": (
                "A struggling family enters the lives of a wealthy household."
            ),
            "price": Decimal("7.49"),
            "certification": "R",
            "genres": ("Drama", "Thriller"),
            "directors": ("Bong Joon Ho",),
            "stars": ("Song Kang-ho",),
        },
        {
            "name": "Spirited Away",
            "year": 2001,
            "time": 125,
            "imdb": 8.6,
            "votes": 900_000,
            "meta_score": 96.0,
            "gross": Decimal("395000000.00"),
            "description": "A girl enters a magical world ruled by spirits.",
            "price": Decimal("5.99"),
            "certification": "PG",
            "genres": ("Animation", "Fantasy"),
            "directors": ("Hayao Miyazaki",),
            "stars": ("Tony Leung Chiu-wai",),
        },
        {
            "name": "Whiplash",
            "year": 2014,
            "time": 106,
            "imdb": 8.5,
            "votes": 1_000_000,
            "meta_score": 89.0,
            "gross": Decimal("49000000.00"),
            "description": "A driven jazz drummer faces a ruthless instructor.",
            "price": Decimal("4.99"),
            "certification": "R",
            "genres": ("Drama",),
            "directors": ("Damien Chazelle",),
            "stars": ("J.K. Simmons",),
        },
        {
            "name": "Arrival",
            "year": 2016,
            "time": 116,
            "imdb": 7.9,
            "votes": 800_000,
            "meta_score": 81.0,
            "gross": Decimal("203000000.00"),
            "description": "A linguist learns to communicate with alien visitors.",
            "price": Decimal("5.49"),
            "certification": "PG-13",
            "genres": ("Drama", "Sci-Fi"),
            "directors": ("Denis Villeneuve",),
            "stars": ("Amy Adams",),
        },
        {
            "name": "Knives Out",
            "year": 2019,
            "time": 130,
            "imdb": 7.9,
            "votes": 850_000,
            "meta_score": 82.0,
            "gross": Decimal("312000000.00"),
            "description": "A detective investigates a novelist's suspicious death.",
            "price": Decimal("6.49"),
            "certification": "PG-13",
            "genres": ("Comedy", "Mystery"),
            "directors": ("Rian Johnson",),
            "stars": ("Edward Norton",),
        },
        {
            "name": "The Grand Budapest Hotel",
            "year": 2014,
            "time": 99,
            "imdb": 8.1,
            "votes": 900_000,
            "meta_score": 88.0,
            "gross": Decimal("174000000.00"),
            "description": "A concierge and lobby boy become involved in a mystery.",
            "price": Decimal("3.99"),
            "certification": "R",
            "genres": ("Comedy", "Drama"),
            "directors": ("Wes Anderson",),
            "stars": ("Ralph Fiennes",),
        },
    )

    session.add_all([
        *certifications.values(),
        *genres.values(),
        *directors.values(),
        *stars.values(),
    ])
    for data in movie_data:
        movie = Movie(
            name=data["name"],
            year=data["year"],
            time=data["time"],
            imdb=data["imdb"],
            votes=data["votes"],
            meta_score=data["meta_score"],
            gross=data["gross"],
            description=data["description"],
            price=data["price"],
            certification=certifications[data["certification"]],
            genres=[genres[name] for name in data["genres"]],
            directors=[directors[name] for name in data["directors"]],
            stars=[stars[name] for name in data["stars"]],
        )
        session.add(movie)
    session.commit()
