from models.book import Book
from services.storage_service import StorageService


class ValidationError(Exception):
    """Ошибка валидации данных книги."""


class BookService:
    EMPTY_FIELD_ERROR = "Поле не может быть пустым"
    INVALID_PAGES_NUMBER_ERROR = "Количество страниц должно быть числом"
    INVALID_PAGES_POSITIVE_ERROR = "Количество страниц должно быть больше 0"

    def __init__(self, storage: StorageService) -> None:
        self.storage = storage
        self.books: list[Book] = self.storage.load_books()

    def add_book(self, title: str, author: str, genre: str, pages_raw: str) -> Book:
        validated_pages = self.validate_book_data(title, author, genre, pages_raw)
        book = Book(
            title=title.strip(),
            author=author.strip(),
            genre=genre.strip(),
            pages=validated_pages,
        )
        self.books.append(book)
        self.storage.save_books(self.books)
        return book

    def delete_book(self, index: int) -> None:
        if 0 <= index < len(self.books):
            self.books.pop(index)
            self.storage.save_books(self.books)

    def get_books(self) -> list[Book]:
        return list(self.books)

    def filter_books(
        self,
        genre: str = "",
        min_pages: str = "",
        sort_desc: bool = False,
    ) -> list[Book]:
        filtered = self.books
        genre = genre.strip().lower()

        if genre:
            filtered = [book for book in filtered if book.genre.strip().lower() == genre]

        min_pages = min_pages.strip()
        if min_pages:
            try:
                pages_limit = int(min_pages)
            except ValueError as error:
                raise ValidationError(self.INVALID_PAGES_NUMBER_ERROR) from error
            if pages_limit <= 0:
                raise ValidationError(self.INVALID_PAGES_POSITIVE_ERROR)
            filtered = [book for book in filtered if book.pages > pages_limit]

        return sorted(filtered, key=lambda book: book.pages, reverse=sort_desc)

    @classmethod
    def validate_book_data(cls, title: str, author: str, genre: str, pages_raw: str) -> int:
        if not title.strip() or not author.strip() or not genre.strip() or not pages_raw.strip():
            raise ValidationError(cls.EMPTY_FIELD_ERROR)

        try:
            pages = int(pages_raw)
        except ValueError as error:
            raise ValidationError(cls.INVALID_PAGES_NUMBER_ERROR) from error

        if pages <= 0:
            raise ValidationError(cls.INVALID_PAGES_POSITIVE_ERROR)

        return pages
