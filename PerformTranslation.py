""" Creates an PPK (Pickled Polari) file with marked-up Polari as
 part of the 2012 version of the Polari Bible
 (C) 2004-2012 Tim Greening-Jackson """

Id = ""

from PolariBible import *
import re
import time
import pickle
import argparse
import os
from concurrent.futures import ProcessPoolExecutor

def ProcessDictionaryEntries(b):
    """ Takes a list of dictionary entries from a file and
     processes it line by line, discarding comments and
     then covnerting each source:destination pair in to
     a DictionaryEntry object. """
    t = []
    for l in b:
        try:
            r, s = l.strip().split('#')[0].split(':')
        except ValueError:
            pass
        else:
            t.append(Translation(r, s))
    return t        
        
def CompileTranslationDictionary(files):
    """ Given a list of filenames, reads the contents of each in to a buffer,
     passes that buffer to ProcessDictionaryEntries (which produces a
     translation table). The completed table is returned to the caller. """
    
    table = []
    if type(files) == str:
        files = [files]
    if type(files) != list:
        print("To compile the dictionary I require a list of files. Instead I got {foo}".format(foo=files))
    else:
        for f in files:
            if type(f) != str:
                print("'{s}' is not a valid filename".format(s=f))
                continue
            try:
                buff = open(f, 'r').readlines()
            except IOError:
                print("Having problems opening '{f}' for reading".format(f=f))
            else:
                print("Reading dictionary file {}".format(f))
                table += ProcessDictionaryEntries(buff)
    return table
    
def Polarify(verse, rules):
    """Apply the dictionary in order and record the English text of each match."""
    tokenised = verse
    occurrences = []

    def store_match(match):
        occurrences.append((match.group(), polari))
        return f"<token>{len(occurrences) - 1}</token>"

    for pattern, polari in rules:
        tokenised = pattern.sub(store_match, tokenised)

    def render_match(match):
        english, translation = occurrences[int(match[1])]
        if match.start() == 0:
            translation = translation.capitalize()
        return f"<polari><from>{english}</from><to>{translation}</to></polari>"

    # Handle a substitution at the start of each sentence, before expanding
    # its markup so punctuation in a match cannot split the markup.
    return ". ".join(
        re.sub(r"<token>(\d+)</token>", render_match, sentence.strip())
        for sentence in tokenised.split(".")
    )


def ProcessBook(book, rules):
    for chapter in book.chapters:
        for verse in chapter.verses:
            verse.text = Polarify(verse.text, rules)


def PrepareWorker(table):
    global rules
    rules = [
        (re.compile(r"\b{}\b".format(entry.english), re.IGNORECASE),
         entry.polari)
        for entry in table
    ]


def TranslateBook(book):
    ProcessBook(book, rules)
    return book


def ProcessBible(bible, table, jobs=1):
    if jobs == 1 or len(bible) < 2:
        PrepareWorker(table)
        return [TranslateBook(book) for book in bible]

    with ProcessPoolExecutor(max_workers=min(jobs, len(bible)),
                             initializer=PrepareWorker, initargs=(table,)) as pool:
        # map returns books in input order, regardless of when workers finish.
        return list(pool.map(TranslateBook, bible))


def WriteLexicon(t):
    # Writes the lexicon of Polari words and phrases used in the translation

    f = open('lexicon.rhtml', 'w')
    f.write('<h1>Lexicon of Polari words and phrases</h1>\n')
    s = {k.polari:[] for k in t}
    for k in t:
        s[k.polari].append(k.english)

    for m in sorted(s):
        f.write('<p><em>{}</em>: {}\n'.format(m, ", ".join(s[m])))

    f.close()

def ProcessRawText():
    """ Slurp the text in and go through it line by line. The start
     of a new book (e.g. Genesis) is caught using the regexp
     and a new "Book" instance started. Chapter and verse indicators
     are at the beginning of each new verse. Note that a particular
     verse can be split on to multiple lines. """
    buff = open('kjv12.txt', 'r').readlines()
    print("Processing raw bible text ({} lines)".format(len(buff)))
    bookre  = re.compile(r'^Book (?P<index>\d+)\s+(?P<title>\w.*)$')
    blankre = re.compile(r'^\s*$')
    versere = re.compile(r'^(?P<ref>\d+:\d+)\s*(?P<text>.*)$')
    index = 0
    Bible = []
    for line in buff:
        line = line.strip()
        # Ignore blank lines
        if re.match(blankre, line): continue
        m = re.match(bookre, line)
        if m:
            index = int(m.groupdict()['index'])
            Bible.append(Book(index, m.groupdict()['title']))
            oldchapnum = 0
            continue
        if index == 0: continue
        # All verses begin nnn:mmm, so we can use this as a delimiter,
        # and also if nnn changes it indicates a new chapter.
        m = re.match(versere, line)
        if m:
            (chapnum, versenum) = map(int, m.groupdict()['ref'].split(':'))
            if oldchapnum != chapnum:
                oldchapnum = chapnum
                Bible[-1].chapters.append(Chapter(chapnum))
            Bible[-1].chapters[-1].verses.append(Verse(versenum,m.groupdict()['text']))
        else:
            Bible[-1].chapters[-1].verses[-1].text += " " + line
        
    return Bible        


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description="Translate the King James Bible into Polari.")
    parser.add_argument("--jobs", type=int, default=min(os.cpu_count() or 1, 8),
                        help="number of worker processes (default: up to 8)")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")

    dictfiles = ['phrases.dict', 'words.dict']
    table = CompileTranslationDictionary(dictfiles)
    bible = ProcessRawText()
    bible = ProcessBible(bible, table, args.jobs)
    pickled="bible.pkl"
    with open(pickled, "wb") as picklefile:
        print("Dumping bible to {}".format(pickled))
        pickle.dump(bible, picklefile)
    pickled="dictionaries.pkl"
    with open(pickled, "wb") as picklefile:
        print("Dumping dictionaries to {}".format(pickled))
        pickle.dump(table, picklefile)
