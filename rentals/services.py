import requests
from .models import Book

OPENLIBRARY_URL = "https://openlibrary.org/search.json"

def fetch_book_from_openlibrary(title):
    params = {"title": title}
    res = requests.get(OPENLIBRARY_URL, params=params, timeout=5)
    data = res.json()
    docs = data.get("docs", [])
    if not docs:
        return None

    doc = docs[0]

    pages = doc.get("number_of_pages_median") or doc.get("number_of_pages") or 100

    return {
        "title": doc.get("title", title),
        "author": ", ".join(doc.get("author_name", [])) if doc.get("author_name") else "",
        "page_count": pages,
        "openlibrary_key": doc.get("key")
    }
