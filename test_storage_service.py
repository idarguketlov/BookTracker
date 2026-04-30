from pathlib import Path

from models.book import Book
from services.storage_service import StorageService


def test_save_and_load_books(tmp_path: Path):
    data_file = tmp_path / "data.json"
    storage = StorageService(data_file)
    books = [
        Book(title="Книга 1", author="Автор 1", genre="Фантастика", pages=123),
        Book(title="Книга 2", author="Автор 2", genre="Роман", pages=321),
    ]

    storage.save_books(books)
    loaded = storage.load_books()

    assert len(loaded) == 2
    assert loaded[0].title == "Книга 1"
    assert loaded[1].pages == 321


def test_load_missing_file_returns_empty_list(tmp_path: Path):
    storage = StorageService(tmp_path / "not_exists.json")
    assert storage.load_books() == []


def test_load_corrupted_json_returns_empty_list(tmp_path: Path):
    data_file = tmp_path / "data.json"
    data_file.write_text("{invalid json", encoding="utf-8")
    storage = StorageService(data_file)

    assert storage.load_books() == []
