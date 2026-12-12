"""Render the translated text and illustrations as a static reading edition."""
from html import escape
from pathlib import Path
import pickle
import re
import shutil

from PolariBible import Book

SITE = Path("bible")
REPOSITORY = "https://github.com/TimGJ/PolariBible"
SUBSTITUTION = re.compile(r"<polari><from>(.*?)</from><to>(.*?)</to></polari>")


def render_verse(text):
    parts = []
    offset = 0
    for substitution in SUBSTITUTION.finditer(text):
        parts.extend((escape(text[offset:substitution.start()]),
                      f'<em class="polari" title="{escape(substitution[1])}">'
                      f'{escape(substitution[2])}</em>'))
        offset = substitution.end()
    parts.append(escape(text[offset:]))
    return "".join(parts)


def layout(title, content, prefix=""):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<link rel="stylesheet" href="{prefix}assets/style.css">
<script src="{prefix}assets/reader.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="wordmark" href="{prefix}index.html">Polari Bible</a>
  <nav aria-label="Main navigation">
    <a href="{prefix}books/">Books</a>
    <a href="{prefix}about.html">About</a>
    <a href="{prefix}downloads/polari-bible.pdf">PDF</a>
  </nav>
</header>
<main id="main">{content}</main>
<footer class="site-footer">
  <span>The Polari Bible · Seventh Edition</span>
  <a href="{REPOSITORY}">Source on GitHub</a>
</footer>
</body>
</html>
"""


def book_link(book, prefix=""):
    return f'<a href="{prefix}{book.stem}.html">{escape(book.title)}</a>'


def book_directory(books, site_prefix="", heading_level=2):
    groups = []
    for testament in ("Old", "New"):
        links = "\n".join(f"<li>{book_link(book, site_prefix + 'books/')}</li>"
                          for book in books if book.testament == testament)
        groups.append(f'<section class="book-group" id="{testament.lower()}-testament">'
                      f'<h{heading_level}>{testament} Testament</h{heading_level}>'
                      f'<ul class="book-list">{links}</ul></section>')
    return f"""<p class="directory-extra"><a href="{site_prefix}about.html">Introduction and Credits</a></p>
<div class="book-groups">{"".join(groups)}</div>
<p class="directory-extra"><a href="{site_prefix}glossary.html">Glossary</a></p>"""


def book_page(book: Book, previous, following):
    label = "Psalm" if book.psalms else "Chapter"
    chapter_links = []
    chapters = []
    for chapter in book.chapters:
        anchor = f"chapter-{chapter.index}"
        chapter_links.append(f'<a href="#{anchor}">{chapter.index}</a>')
        verses = []
        for verse in chapter.verses:
            ref = f"{chapter.index}:{verse.index}"
            verse_id = f"{anchor}-verse-{verse.index}"
            verses.append(f'<p class="verse" id="{verse_id}">'
                          f'<a class="verse-number" href="#{verse_id}" aria-label="Verse {ref}">'
                          f'{verse.index}</a> {render_verse(verse.text)}</p>')
        chapters.append(f'<section class="chapter" id="{anchor}">'
                        f'<h2>{label} {chapter.index}</h2>{"".join(verses)}</section>')

    navigation = []
    if previous:
        navigation.append(f'<div><span>Previous book</span>{book_link(previous)}</div>')
    else:
        navigation.append('<div><a href="../about.html">← Introduction and Credits</a></div>')
    if following:
        navigation.append(f'<div><span>Next book</span>{book_link(following)}</div>')
    else:
        navigation.append('<div><a href="../glossary.html">Glossary →</a></div>')
    return f"""<article class="reader">
  <header class="reader-header">
    <a class="back" href="./">← All books</a>
    <p class="kicker">{book.testament} Testament</p>
    <h1>{escape(book.title)}</h1>
  </header>
  <details class="chapter-nav" open>
    <summary>Jump to a {label.lower()}</summary>
    <nav aria-label="{label} index">{"".join(chapter_links)}</nav>
  </details>
  {"".join(chapters)}
  <nav class="adjacent" aria-label="Adjacent books">{"".join(navigation)}</nav>
</article>"""


def glossary_page(entries, last_book):
    meanings = {}
    for entry in entries:
        meanings.setdefault(entry.polari, set()).add(entry.english)
    terms = []
    for term in sorted(meanings, key=str.casefold):
        english = ", ".join(sorted(meanings[term], key=str.casefold))
        terms.append(f"<div><dt>{escape(term)}</dt><dd>{escape(english)}</dd></div>")
    return f"""<article class="about">
  <h1>Glossary</h1>
  <dl class="glossary">{"".join(terms)}</dl>
  <nav class="adjacent" aria-label="Previous reading">
    <div><span>Previous book</span>{book_link(last_book, "books/")}</div>
  </nav>
</article>"""


def write_page(path, title, content, prefix=""):
    (SITE / path).write_text(layout(title, content, prefix), encoding="utf-8")


def main():
    with Path("bible.pkl").open("rb") as source:
        books = pickle.load(source)

    with Path("dictionaries.pkl").open("rb") as source:
        dictionary = pickle.load(source)

    for directory in ("assets", "books", "downloads"):
        (SITE / directory).mkdir(parents=True, exist_ok=True)
    for asset in ("style.css", "reader.js"):
        shutil.copyfile(Path("site") / asset, SITE / "assets" / asset)
    shutil.copyfile("build/images/GoodSamaritan.png", SITE / "assets" / "good-samaritan.png")
    shutil.copyfile("build/pdf/bible.pdf", SITE / "downloads" / "polari-bible.pdf")

    write_page("index.html", "The Polari Bible", f"""
<section class="hero">
  <div class="hero-copy">
    <p class="kicker">The Seventh Edition</p>
    <h1>The Polari<br>Bible</h1>
    <p class="lede">The King James Bible in Polari, from the Manchester House of the Sisters of Perpetual Indulgence.</p>
    <div class="hero-actions">
      <a class="button" href="books/">Read the Bible</a>
      <a href="downloads/polari-bible.pdf">Download the PDF ↓</a>
    </div>
  </div>
  <figure class="hero-art">
    <img src="assets/good-samaritan.png" alt="The Good Samaritan, an illustration from the Polari Bible">
  </figure>
</section>
<section class="browse" aria-labelledby="books-heading">
  <h2 id="books-heading">Books</h2>
  {book_directory(books, heading_level=3)}
</section>""")

    write_page("books/index.html", "Books · The Polari Bible", f"""
<div class="directory">
  <h1>Books of the Bible</h1>
  <div class="book-filter" hidden>
    <label for="book-query">Find a book</label>
    <input type="search" id="book-query" autocomplete="off" placeholder="e.g. Psalms">
    <p class="filter-status" role="status"></p>
  </div>
  {book_directory(books, site_prefix="../")}
</div>""", "../")

    introduction = Path("introduction.txt").read_text(encoding="utf-8")
    write_page("about.html", "Introduction and credits · The Polari Bible", f"""
<article class="about">
  {introduction}
  <nav class="adjacent" aria-label="Next reading">
    <div><span>Start the Old Testament</span>{book_link(books[0], "books/")}</div>
  </nav>
</article>""")
    write_page("glossary.html", "Glossary · The Polari Bible", glossary_page(dictionary, books[-1]))

    for index, book in enumerate(books):
        previous = books[index - 1] if index else None
        following = books[index + 1] if index + 1 < len(books) else None
        write_page(f"books/{book.stem}.html", f"{book.title} · The Polari Bible",
                   book_page(book, previous, following), "../")


if __name__ == "__main__":
    main()
