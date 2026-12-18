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
