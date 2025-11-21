# # rentals/services.py
# import requests
# from django.conf import settings
# from .models import Book

# OPENLIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"

# def fetch_book_from_openlibrary(title: str) -> dict | None:
#     params = {"title": title}
#     resp = requests.get(OPENLIBRARY_SEARCH_URL, params=params, timeout=5)
#     resp.raise_for_status()
#     data = resp.json()
#     docs = data.get("docs") or []
#     if not docs:
#         return None

#     doc = docs[0]  # simplest: first matching result

#     # prefer number_of_pages_median, fallback to something safe
#     pages = (
#         doc.get("number_of_pages_median")
#         or doc.get("number_of_pages")
#         or 100  # fallback default
#     )

#     return {
#         "title": doc.get("title") or title,
#         "author": ", ".join(doc.get("author_name", [])) if doc.get("author_name") else None,
#         "page_count": int(pages),
#         "openlibrary_key": doc.get("key"),
#     }

# def get_or_create_book_by_title(title: str) -> Book:
#     # First try to find existing by exact title
#     book = Book.objects.filter(title__iexact=title).first()
#     if book:
#         return book

#     ol_data = fetch_book_from_openlibrary(title)
#     if not ol_data:
#         # fallback minimal book with default page count
#         return Book.objects.create(title=title, page_count=100)

#     return Book.objects.create(
#         title=ol_data["title"],
#         author=ol_data["author"],
#         page_count=ol_data["page_count"],
#         openlibrary_key=ol_data["openlibrary_key"],
#     )
