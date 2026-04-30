import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from services.book_service import BookService, ValidationError


class BookTrackerApp(ctk.CTk):
    def __init__(self, service: BookService) -> None:
        super().__init__()
        self.service = service
        self.filtered_indices: list[int] = []

        self.title("Трекер прочитанных книг")
        self.geometry("900x650")

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self.refresh_table()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        form_frame = ctk.CTkFrame(self)
        form_frame.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        form_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.title_entry = self._labeled_entry(form_frame, "Название книги", 0, 0)
        self.author_entry = self._labeled_entry(form_frame, "Автор", 0, 1)
        self.genre_entry = self._labeled_entry(form_frame, "Жанр", 0, 2)
        self.pages_entry = self._labeled_entry(form_frame, "Количество страниц", 0, 3)

        add_button = ctk.CTkButton(form_frame, text="Добавить книгу", command=self.add_book)
        add_button.grid(row=2, column=0, columnspan=4, padx=8, pady=(4, 8), sticky="ew")

        filters_frame = ctk.CTkFrame(self)
        filters_frame.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="ew")
        filters_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(filters_frame, text="Фильтр по жанру").grid(row=0, column=0, padx=8, pady=(8, 2), sticky="w")
        self.genre_filter_entry = ctk.CTkEntry(filters_frame, placeholder_text="Например, Фантастика")
        self.genre_filter_entry.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="ew")

        ctk.CTkLabel(filters_frame, text="Книги с количеством страниц больше").grid(
            row=0, column=1, padx=8, pady=(8, 2), sticky="w"
        )
        self.min_pages_filter_entry = ctk.CTkEntry(filters_frame, placeholder_text="Например, 200")
        self.min_pages_filter_entry.grid(row=1, column=1, padx=8, pady=(0, 8), sticky="ew")

        self.sort_desc_var = tk.BooleanVar(value=False)
        sort_checkbox = ctk.CTkCheckBox(
            filters_frame,
            text="Сортировать по страницам (по убыванию)",
            variable=self.sort_desc_var,
            onvalue=True,
            offvalue=False,
        )
        sort_checkbox.grid(row=1, column=2, padx=8, pady=(0, 8), sticky="w")

        apply_filter_button = ctk.CTkButton(filters_frame, text="Применить фильтры", command=self.apply_filters)
        apply_filter_button.grid(row=1, column=3, padx=8, pady=(0, 8), sticky="ew")

        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, padx=12, pady=(0, 12), sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame, columns=("title", "author", "genre", "pages"), show="headings")
        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страницы")
        self.tree.column("title", width=280)
        self.tree.column("author", width=220)
        self.tree.column("genre", width=160)
        self.tree.column("pages", width=100, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.grid(row=3, column=0, padx=12, pady=(0, 12), sticky="ew")
        bottom_frame.grid_columnconfigure((0, 1), weight=1)

        self.total_label = ctk.CTkLabel(bottom_frame, text="Всего книг: 0")
        self.total_label.grid(row=0, column=0, padx=8, pady=8, sticky="w")

        delete_button = ctk.CTkButton(bottom_frame, text="Удалить книгу", command=self.delete_selected_book)
        delete_button.grid(row=0, column=1, padx=8, pady=8, sticky="e")

    @staticmethod
    def _labeled_entry(parent: ctk.CTkFrame, label_text: str, row: int, column: int) -> ctk.CTkEntry:
        ctk.CTkLabel(parent, text=label_text).grid(row=row, column=column, padx=8, pady=(8, 2), sticky="w")
        entry = ctk.CTkEntry(parent)
        entry.grid(row=row + 1, column=column, padx=8, pady=(0, 8), sticky="ew")
        return entry

    def add_book(self) -> None:
        try:
            self.service.add_book(
                title=self.title_entry.get(),
                author=self.author_entry.get(),
                genre=self.genre_entry.get(),
                pages_raw=self.pages_entry.get(),
            )
        except ValidationError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.title_entry.delete(0, "end")
        self.author_entry.delete(0, "end")
        self.genre_entry.delete(0, "end")
        self.pages_entry.delete(0, "end")

        self.refresh_table()

    def apply_filters(self) -> None:
        try:
            books = self.service.filter_books(
                genre=self.genre_filter_entry.get(),
                min_pages=self.min_pages_filter_entry.get(),
                sort_desc=self.sort_desc_var.get(),
            )
        except ValidationError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self._render_books(books)

    def refresh_table(self) -> None:
        books = self.service.filter_books(sort_desc=self.sort_desc_var.get())
        self._render_books(books)

    def _render_books(self, books) -> None:
        self.tree.delete(*self.tree.get_children())
        all_books = self.service.get_books()
        self.filtered_indices = []

        for book in books:
            self.tree.insert("", "end", values=(book.title, book.author, book.genre, book.pages))
            try:
                self.filtered_indices.append(all_books.index(book))
            except ValueError:
                continue

        self.total_label.configure(text=f"Всего книг: {len(books)}")

    def delete_selected_book(self) -> None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showerror("Ошибка", "Выберите книгу для удаления")
            return

        item_id = selection[0]
        visible_index = self.tree.index(item_id)

        if not (0 <= visible_index < len(self.filtered_indices)):
            messagebox.showerror("Ошибка", "Не удалось определить выбранную книгу")
            return

        real_index = self.filtered_indices[visible_index]
        self.service.delete_book(real_index)
        self.refresh_table()
