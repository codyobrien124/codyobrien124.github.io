"""Run the bedtime scripts offline. Every 200 response is a real Open Library response
captured on Dec 12 2026 (work records trimmed). The test also checks that the scripts
build exactly the URLs that were called live."""
import contextlib, io, json, os, random, runpy, sys
from urllib.parse import urlencode
import requests

FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
LIVE = {
    "https://openlibrary.org/search.json?q=dragons&fields=key%2Ctitle%2Cauthor_name%2Cfirst_publish_year%2Ccover_i&limit=3": "search_dragons_basic.json",
    "https://openlibrary.org/search.json?q=subject%3A%22dragons%22+subject%3A%22picture+books%22&fields=key%2Ctitle%2Cauthor_name%2Cfirst_publish_year%2Ccover_i&limit=5": "search_dragons_picture.json",
    "https://openlibrary.org/search.json?q=subject%3A%22qwzxvbnm%22+subject%3A%22picture+books%22&fields=key%2Ctitle%2Cauthor_name%2Cfirst_publish_year%2Ccover_i&limit=5": "search_nomatch.json",
    "https://openlibrary.org/works/OL16263000W.json": "work_OL16263000W.json",
    "https://openlibrary.org/works/OL1938251W.json": "work_OL1938251W.json",
}

class Fake:
    def __init__(self, status, body): self.status_code, self._b = status, body
    def json(self): return self._b
    def raise_for_status(self):
        if self.status_code >= 400: raise requests.HTTPError(f"{self.status_code} Server Error")

def fake_get(mode):
    def get(url, params=None, headers=None, timeout=None, **kw):
        assert timeout, "every call needs a timeout"
        full = url + ("?" + urlencode(params) if params else "")
        print("  URL:", full)
        if mode == "down": raise requests.exceptions.ConnectionError("Name or service not known")
        if mode == "503": return Fake(503, {})
        assert full in LIVE, "URL differs from the one tested live"
        return Fake(200, json.load(open(os.path.join(FIX, LIVE[full]))))
    return get

def run(scripts, name, argv, mode="ok", seed=None):
    sys.path.insert(0, scripts)
    sys.modules.pop("openlibrary", None)
    import openlibrary
    openlibrary.session.get = fake_get(mode)
    requests.get = fake_get(mode)
    assert openlibrary.session.headers["User-Agent"].startswith("BedtimeBookFinder")
    if seed is not None: random.seed(seed)
    sys.argv = [name] + argv
    print(f"=== {name} {' '.join(argv)} [{mode}] ===")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try: code = runpy.run_path(os.path.join(scripts, name), run_name="__main__")
        except SystemExit as e: code = e.code
    print(out.getvalue() + f"  exit={code}\n")

S = sys.argv[1]
run(S, "first_request.py", [])
run(S, "bedtime.py", ["dragons"])
for seed in range(6):  # make sure both work-record shapes get exercised
    random.seed(seed); pick = random.choice(range(5))
    if pick in (0, 1): run(S, "bedtime.py", ["dragons", "--surprise"], seed=seed)
run(S, "bedtime.py", ["qwzxvbnm"])
run(S, "bedtime.py", ["dragons"], mode="503")
run(S, "bedtime.py", ["dragons"], mode="down")
