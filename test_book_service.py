import pytest

from services.book_service import BookService, ValidationError
from services.storage_service import StorageService


@pytest.fixture
def service(tmp_path):
    data_file = tmp_path / "data.json"
    storage = StorageService(data_file)
    return BookService(storage)


def test_validate_empty_field_raises(service):
    with pytest.raises(ValidationError, match="Поле не может быть пустым"):
        service.add_book("", "Автор", "Жанр", "100")


def test_validate_pages_must_be_number(service):
    with pytest.raises(ValidationError, match="Количество страниц должно быть числом"):
        service.add_book("Книга", "Автор", "Жанр", "abc")


def test_validate_pages_must_be_positive(service):
    with pytest.raises(ValidationError, match="Количество страниц должно быть больше 0"):
        service.add_book("Книга", "Автор", "Жанр", "0")


def test_filter_by_genre_and_pages_combined(service):
    service.add_book("Книга 1", "Автор 1", "Фантастика", "150")
    service.add_book("Книга 2", "Автор 2", "Фантастика", "300")
    service.add_book("Книга 3", "Автор 3", "Роман", "500")

    result = service.filter_books(genre="Фантастика", min_pages="200")

    assert len(result) == 1
    assert result[0].title == "Книга 2"


def test_filter_sort_desc(service):
    service.add_book("Книга 1", "Автор 1", "Фантастика", "150")
    service.add_book("Книга 2", "Автор 2", "Фантастика", "300")
    service.add_book("Книга 3", "Автор 3", "Роман", "500")

    result = service.filter_books(sort_desc=True)

    assert [book.pages for book in result] == [500, 300, 150]
