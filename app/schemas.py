from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class NamedEntityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class MovieRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uuid: str
    name: str
    year: int
    time: int = Field(description="Duration in minutes")
    imdb: float
    votes: int
    meta_score: float | None
    gross: Decimal | None
    description: str
    price: Decimal
    certification: NamedEntityRead
    genres: list[NamedEntityRead]
    stars: list[NamedEntityRead]
    directors: list[NamedEntityRead]

    @field_serializer("gross", "price", when_used="json")
    def serialize_decimal(self, value: Decimal | None) -> float | None:
        return float(value) if value is not None else None


class MoviePage(BaseModel):
    items: list[MovieRead]
    total: int
    page: int
    page_size: int
    pages: int


class GenreWithMovieCount(NamedEntityRead):
    movie_count: int
