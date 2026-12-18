"""A small client for the parts of Open Library that a book finder needs.

Keep API details in this file, so the rest of your app only works with Book objects.
"""
from dataclasses import dataclass

import requests

BASE_URL = "https://openlibrary.org"
COVERS_URL = "https://covers.openlibrary.org/b/id"
# Open Library asks regular users to name their app and give a contact address.
USER_AGENT = "BedtimeBookFinder/0.1 (you@example.com)"

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})


class OpenLibraryError(Exception):
    """Raised when Open Library can't be reached or returns an error."""


@dataclass
class Book:
    title: str
    authors: list
    year: int | None
    work_key: str
    cover_url: str | None


def _get_json(path, params=None):
    try:
        response = session.get(f"{BASE_URL}{path}", params=params, timeout=10)
    except requests.exceptions.RequestException as error:
        raise OpenLibraryError(f"Couldn't reach Open Library: {error}") from error
    if response.status_code != 200:
        raise OpenLibraryError(f"Open Library returned HTTP {response.status_code} for {path}")
    return response.json()


def cover_url(cover_id, size="M"):
    """Build a cover image URL. Sizes are S, M and L."""
    return f"{COVERS_URL}/{cover_id}-{size}.jpg" if cover_id else None


def find_picture_books(topic, limit=5):
    """Return picture books whose subjects include the topic, best matches first."""
    params = {
        "q": f'subject:"{topic}" subject:"picture books"',
        "fields": "key,title,author_name,first_publish_year,cover_i",
        "limit": limit,
    }
    data = _get_json("/search.json", params)
    return [
        Book(
            title=doc["title"],
            # Some records list the same author twice; dict.fromkeys drops repeats in order.
            authors=list(dict.fromkeys(doc.get("author_name", []))),
            year=doc.get("first_publish_year"),
            work_key=doc["key"],
            cover_url=cover_url(doc.get("cover_i")),
        )
        for doc in data["docs"]
    ]


def get_description(work_key):
    """Return a work's description as plain text, or None if it has none."""
    work = _get_json(f"{work_key}.json")
    description = work.get("description")
    # Descriptions come back either as a string or as {"type": ..., "value": ...}.
    if isinstance(description, dict):
        description = description.get("value")
    return description
