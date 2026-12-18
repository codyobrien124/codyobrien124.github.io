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
