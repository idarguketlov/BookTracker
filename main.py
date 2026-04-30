from pathlib import Path

from services.book_service import BookService
from services.storage_service import StorageService
from ui.app import BookTrackerApp


def main() -> None:
    data_file = Path(__file__).parent / "data" / "data.json"
    storage = StorageService(data_file)
    service = BookService(storage)

    app = BookTrackerApp(service)
    app.mainloop()


if __name__ == "__main__":
    main()
