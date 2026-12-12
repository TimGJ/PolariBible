"""Check the complete generated edition, including every local URL and anchor."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.references = []
        self.ids = set()
        self.book_groups = {}
        self.book_group = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if anchor := attributes.get("id"):
            if anchor in self.ids:
                raise ValueError(f"Duplicate ID: {anchor}")
            self.ids.add(anchor)
        if tag == "section" and attributes.get("class") == "book-group":
            self.book_group = anchor
            self.book_groups[anchor] = []
        if tag == "a" and self.book_group and "href" in attributes:
            self.book_groups[self.book_group].append(attributes["href"])
        self.references.extend(attributes[name] for name in ("href", "src")
                               if attributes.get(name))


    def handle_endtag(self, tag):
        if tag == "section":
            self.book_group = None


def main():
    site = Path("bible").resolve()
    pages = {path: Page(path) for path in site.rglob("*.html")}
    if len(list((site / "books").glob("*.html"))) != 67:
        raise SystemExit("Expected all 66 books and a book index")
    if not {site / "index.html", site / "about.html", site / "glossary.html"}.issubset(pages):
        raise SystemExit("Missing the home, introduction or glossary page")

    if "books/genesis.html" not in pages[site / "about.html"].references:
        raise SystemExit("The introduction must link to Genesis")
    if "../glossary.html" not in pages[site / "books/revelation.html"].references:
        raise SystemExit("Revelation must link to the glossary")

    book_pages = set((site / "books").glob("*.html")) - {site / "books/index.html"}
    expected_groups = {
        "old-testament": (39, "genesis.html", "malachi.html"),
        "new-testament": (27, "matthew.html", "revelation.html"),
    }
    for directory in (site / "index.html", site / "books/index.html"):
        groups = pages[directory].book_groups
        if list(groups) != list(expected_groups):
            raise SystemExit(f"{directory.name}: expected Old Testament and New Testament")
        listed_books = set()
        for group, (count, first, last) in expected_groups.items():
            links = groups[group]
            targets = [(directory.parent / link).resolve() for link in links]
            if len(targets) != count or (targets[0].name, targets[-1].name) != (first, last):
                raise SystemExit(f"{directory.name}: incomplete or misordered {group}")
            listed_books.update(targets)
        if listed_books != book_pages:
            raise SystemExit(f"{directory.name}: the directory must link to all 66 books")

    for path, page in pages.items():
        for link in page.references:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(site) or not target.is_file():
                raise SystemExit(f"{path.relative_to(site)}: broken link {link}")
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                raise SystemExit(f"{path.relative_to(site)}: broken anchor {link}")

    for relative, magic in (
        ("assets/good-samaritan.png", b"\x89PNG\r\n\x1a\n"),
        ("downloads/polari-bible.pdf", b"%PDF-"),
    ):
        with (site / relative).open("rb") as file:
            if file.read(len(magic)) != magic:
                raise SystemExit(f"Invalid generated file: {relative}")

    print(f"Validated {len(pages)} HTML pages, linked assets and chapter/verse anchors")


if __name__ == "__main__":
    main()
