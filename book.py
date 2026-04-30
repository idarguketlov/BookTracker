from dataclasses import dataclass, asdict


@dataclass
class Book:
    title: str
    author: str
    genre: str
    pages: int

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        return cls(
            title=str(data["title"]),
            author=str(data["author"]),
            genre=str(data["genre"]),
            pages=int(data["pages"]),
        )
