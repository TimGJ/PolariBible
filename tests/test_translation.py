from copy import deepcopy
import unittest

from BuildWebsite import render_verse
from PerformTranslation import ProcessBible, ProcessDictionaryEntries
from PolariBible import Book, Chapter, Verse


class TranslationTests(unittest.TestCase):
    def test_workers_preserve_order_and_phrase_precedence(self):
        rules = ProcessDictionaryEntries(["good lord:bona duchess", "good:bona",
                                          "lord:duchess", r"cat(s)?:pussy"])
        books = []
        for number, title in enumerate(["Genesis", "Exodus"], start=1):
            book = Book(number, title)
            chapter = Chapter(1)
            chapter.verses.append(Verse(1, "Good lord. Two cats and a scatalogue."))
            book.chapters.append(chapter)
            books.append(book)

        serial = ProcessBible(deepcopy(books), rules, jobs=1)
        parallel = ProcessBible(deepcopy(books), rules, jobs=2)
        self.assertEqual([book.title for book in parallel], ["Genesis", "Exodus"])
        serial_text = [book.chapters[0].verses[0].text for book in serial]
        parallel_text = [book.chapters[0].verses[0].text for book in parallel]
        self.assertEqual(parallel_text, serial_text)
        self.assertEqual(render_verse(parallel_text[0]),
                         '<em class="polari" title="Good lord">Bona duchess</em>. Two '
                         '<em class="polari" title="cats">pussy</em> and a scatalogue. ')

    def test_verse_html_escapes_source_and_translation(self):
        self.assertEqual(render_verse('A & B <polari><from>"C & D"</from><to>E < F</to></polari>'),
                         'A &amp; B <em class="polari" title="&quot;C &amp; D&quot;">E &lt; F</em>')
