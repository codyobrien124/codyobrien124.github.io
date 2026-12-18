# Find tonight's bedtime story: an Open Library API quickstart

## What you'll build

By the end of this quickstart you'll have a small Python tool that takes a topic, like dragons or trucks, and suggests picture books about it. Ask it for a surprise and it picks one and shows you the blurb. It uses [Open Library](https://openlibrary.org/developers/api), a free, open book catalog run by the Internet Archive. You don't need an account or an API key.

You'll write three files:

- `first_request.py`, a first search that lists books for a keyword.
- `openlibrary.py`, a reusable module that hides the API details behind a simple `Book` object.
- `bedtime.py`, a command-line tool that lists picture books for a topic or picks one at random.

All three files are in this folder if you'd rather run them than type them along with the steps.

## Before you start

- **Python 3.10 or later.** Check with `python3 --version`.
- **Basic Python.** You should be comfortable with functions, dictionaries, lists and `for` loops.
- **The requests library.** Install it with the command below.

```bash
python3 -m pip install requests
```

If you cloned this folder, `python3 -m pip install -r requirements.txt` does the same.

## How Open Library is organized

You'll use three parts of Open Library. None needs a key.

| API | What it does | Example URL |
| --- | --- | --- |
| [Search](https://openlibrary.org/dev/docs/api/search) | Finds works by keyword, title, author or subject | `https://openlibrary.org/search.json?q=dragons` |
| Works | Returns one work's full record, including its description | `https://openlibrary.org/works/OL16263000W.json` |
| [Covers](https://openlibrary.org/dev/docs/api/covers) | Serves cover images by cover ID | `https://covers.openlibrary.org/b/id/8085856-M.jpg` |

Open Library asks you to be a polite guest. Send a `User-Agent` header that names your app and gives a contact address, and keep to about one request a second (three if you identify yourself). It's built for apps like this one, not for bulk downloads ([usage guidelines](https://openlibrary.org/developers/api)).

## Step 1: Run your first search

The Search API needs only one parameter, `q`, the words to search for. The `fields` parameter keeps the response small by asking only for what you'll use.

Save this as `first_request.py`:

```python
import requests

URL = "https://openlibrary.org/search.json"
HEADERS = {"User-Agent": "BedtimeBookFinder/0.1 (you@example.com)"}
params = {
    "q": "dragons",
    "fields": "key,title,author_name,first_publish_year,cover_i",
    "limit": 3,
}

response = requests.get(URL, params=params, headers=HEADERS, timeout=10)
response.raise_for_status()
data = response.json()

print(f"Found {data['numFound']} books. Here are the first {len(data['docs'])}:")
for book in data["docs"]:
    authors = ", ".join(book.get("author_name", ["Unknown author"]))
    print(f"- {book['title']} by {authors} ({book.get('first_publish_year', 'year unknown')})")
```

Replace the placeholder in `HEADERS` with your own app name and email address, then run it with `python3 first_request.py`:

```text
Found 52008 books. Here are the first 3:
- The Book of Dragons by Edith Nesbit (1973)
- Red Dragon by Thomas Harris (1981)
- The Eyes of the Dragon by Stephen King (1959)
```

It works, but look at the second result. *Red Dragon* is a serial-killer thriller, not a bedtime story. A keyword search matches any book that mentions dragons. Step 2 shows how to read the response, and Step 3 narrows the search to picture books.

## Step 2: Read the response

Here is the response behind that output, exactly as Open Library sent it, trimmed to the main fields and the first book:

```json
{
  "numFound": 52008,
  "start": 0,
  "docs": [
    {
      "author_name": ["Edith Nesbit"],
      "cover_i": 4342323,
      "first_publish_year": 1973,
      "key": "/works/OL99529W",
      "title": "The Book of Dragons"
    }
  ]
}
```

Four things to notice:

- **`docs` is the list of results.** `numFound` is the total, and `limit` controls how many come back at once.
- **`author_name` is a list.** A book can have several authors, so join them for display.
- **Some fields can be missing.** Not every record has a year or a cover, so use `.get()` with a fallback instead of square brackets.
- **`key` and `cover_i` lead to more data.** `key` is the path to the work's full record, such as `/works/OL99529W`. `cover_i` is a cover ID you can turn into an image URL. You'll use both in Step 3.

## Step 3: Build the bedtime book finder

To get bedtime stories instead of thrillers, search by subject. Open Library tags each work with subjects, and the `q` parameter accepts field searches like `subject:"dragons"`. Ask for two subjects at once and you only get books tagged with both:

```text
q=subject:"dragons" subject:"picture books"
```

That one change takes the results from 52,008 books to 160, and the top five are all picture books.

<!-- demo:search -->

You'll split the code into two files. `openlibrary.py` talks to the API. `bedtime.py` is the tool people run. Keeping them apart means you can later add a web page or a reading log without touching the API code.

### The API module

Save this as `openlibrary.py`:

```python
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
```

### The command-line tool

Save this as `bedtime.py` in the same folder:

```python
"""Find a picture book for tonight's bedtime story.

Usage:
    python3 bedtime.py dragons
    python3 bedtime.py dragons --surprise
"""
import argparse
import random
import sys
import textwrap

from openlibrary import OpenLibraryError, find_picture_books, get_description


def show_list(books):
    for number, book in enumerate(books, start=1):
        authors = ", ".join(book.authors) or "Unknown author"
        year = book.year or "year unknown"
        print(f"{number}. {book.title} by {authors} ({year})")


def show_pick(book):
    authors = ", ".join(book.authors) or "Unknown author"
    print(f"Tonight's story: {book.title} by {authors}")
    if book.cover_url:
        print(f"Cover: {book.cover_url}")
    description = get_description(book.work_key)
    if description:
        print()
        print(textwrap.fill(textwrap.shorten(description, width=280, placeholder="..."), width=72))


def main():
    parser = argparse.ArgumentParser(description="Find a picture book for tonight's bedtime story.")
    parser.add_argument("topic", nargs="+", help='what the story should be about, such as "dragons"')
    parser.add_argument("--count", type=int, default=5, help="how many books to look at (default 5)")
    parser.add_argument("--surprise", action="store_true", help="pick one book at random and describe it")
    args = parser.parse_args()
    topic = " ".join(args.topic)

    try:
        books = find_picture_books(topic, limit=args.count)
        if not books:
            print(f'No picture books found about "{topic}". Try a simpler topic, like "bears".')
            return 0
        if args.surprise:
            show_pick(random.choice(books))
        else:
            print(f'Picture books about "{topic}":')
            show_list(books)
    except OpenLibraryError as error:
        print(error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Run it with a topic:

```text
$ python3 bedtime.py dragons
Picture books about "dragons":
1. Room on the Broom by Julia Donaldson (2001)
2. Dragons love tacos by Adam Rubin (2012)
3. The cow who climbed a tree by Gemma Merino (2015)
4. The Paper Bag Princess by Robert N. Munsch (1980)
5. Dragon's Merry Christmas (Dragon Tales) by Dav Pilkey (1991)
```

Add `--surprise` and it picks one, fetches its full record and prints the blurb. Your pick will vary:

```text
$ python3 bedtime.py dragons --surprise
Tonight's story: Dragons love tacos by Adam Rubin
Cover: https://covers.openlibrary.org/b/id/8085856-M.jpg

Explores the love dragons have for tacos, and the dangers of feeding
them them anything with spicy salsa.
```

The typo in that blurb ("them them") is in Open Library's record. It's open data that volunteers edit, so you'll meet small mistakes like this.

### How it works

- **Two subjects narrow the search.** `subject:"{topic}" subject:"picture books"` only matches works tagged with both.
- **The `Book` dataclass is the boundary.** `bedtime.py` never sees raw JSON, so a change in the API means a change in one file.
- **Duplicates get cleaned up.** Open Library listed Julia Donaldson twice on *Room on the Broom*. `dict.fromkeys()` removes repeats and keeps the order.
- **Descriptions come in two shapes.** *Room on the Broom* has a plain string. *Dragons Love Tacos* has `{"type": "/type/text", "value": "..."}`. `get_description()` handles both.
- **Covers are just URLs.** `cover_i` plus a size (S, M or L) makes an image link, with no extra API call.
- **One session, one User-Agent.** `requests.Session()` sends your app's name on every call and reuses the connection.

## Common errors

| What you see | Why it happens | What to do |
| --- | --- | --- |
| `Open Library returned HTTP 503 for /search.json` | Open Library is busy or down for maintenance. | Wait a minute and try again. `_get_json()` turns any non-200 status into this message. |
| `Couldn't reach Open Library: ... Name or service not known` | No internet connection, or a proxy or firewall blocks the site. | Check your connection and open https://openlibrary.org in a browser. |
| `No picture books found about "..."` | No work carries both subjects. Subjects are tags people added, so very specific topics often miss. | Try a broader word, like "bears" instead of "grizzly bears", or a plural. |
| `KeyError: 'author_name'` | Not every record has every field. | Use `doc.get("field")` for anything optional, as `find_picture_books()` does. |
| Errors or very slow replies inside a loop | You're sending requests too fast. | Stay under 3 requests a second with a User-Agent, or 1 a second without one. Don't loop over thousands of searches. |

## Next steps

- **Surprise from the whole shelf.** Add `"sort": "random"` to the search parameters so you don't always get the same top five.
- **Show the covers.** Swap `-M` for `-L` in the cover URL for a big image, or add `?default=false` to get a 404 instead of a blank picture when a cover is missing.
- **Try other topics.** Subject searches work for anything that's tagged: `bedtime`, `bears`, `trains`, `friendship`.
- **Grow it into an app.** Because the API code lives in `openlibrary.py`, you can put a small web page or a chat bot on top without rewriting it. Other ideas: save favorites to a file, skip books you've already read, or add a filter for reading age.

## Test it offline

The `test` folder runs all three scripts against real Open Library responses saved on Dec 12, 2026, so you can check every path without a network connection: a normal search, a surprise pick, no matches, a server error and no connection. From this folder, run:

```bash
python3 test/harness.py .
```

Each run prints the URL the script asked for and what it printed. The harness stops with an error if a script builds a different URL from the one that was tested live.

## Credits and usage

**Book data and covers:** Open Library, a project of the Internet Archive. Open Library's licensing page says the Internet Archive doesn't claim new copyright over its catalog data, and it doesn't require a credit line. Crediting it anyway is good manners, so this tutorial names it.

**Usage rules to follow:**

- Send a User-Agent with your app's name and a contact address. Identified apps may make up to 3 requests a second; unidentified ones, 1 a second.
- Don't use the APIs for bulk downloads. Open Library offers monthly data dumps for that.
- Don't use the APIs as the backend of a high-traffic commercial service.
- Book descriptions and cover images belong to their authors and publishers. Showing them in a personal tool is fine; check the rights before you publish them somewhere else.

**Sources** (read Dec 12, 2026):

- Open Library developer APIs: https://openlibrary.org/developers/api
- Search API: https://openlibrary.org/dev/docs/api/search
- Covers API: https://openlibrary.org/dev/docs/api/covers
- Licensing: https://openlibrary.org/developers/licensing
