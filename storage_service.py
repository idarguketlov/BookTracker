import json
from pathlib import Path
from typing import Iterable

from models.book import Book


class StorageService:
    def __init__(self, data_file: str | Path) -> None:
        self.data_file = Path(data_file)

    def load_books(self) -> list[Book]:
        if not self.data_file.exists():
            return []

        try:
            with self.data_file.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except json.JSONDecodeError:
            return []

        if not isinstance(raw_data, list):
            return []

        books: list[Book] = []
        for item in raw_data:
            try:
                books.append(Book.from_dict(item))
            except (KeyError, TypeError, ValueError):
                continue
        return books

    def save_books(self, books: Iterable[Book]) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        data = [book.to_dict() for book in books]
        with self.data_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
