import re
from collections import Counter

"""
Code to find bibliographic short titles in unstructured citation strings

The regular expression was produced by Claude on 25 November 2026 using the following prompt:

From a large list of strings, how would you find the 25 most common initial substrings using python?
I don't need a whole script, just the main logic.

I definitely want to look at variable-length prefixes. I know some things about the forms of the
prefixes I'm looking for; would that be useful information?

There are three patterns to the prefixes I'm looking for. They are:

1. Acronyms of all-capital Latin letters, possibly interspersed with spaces, but truncated by 
   either the end of the string, a punctuation character, or a space followed by either at least 
   one Arabic numeral or a string of mixed-cased Latin characters;
2. Abbreviations mixing capital Latin letters, lower-case Latin letters, spaces and the period (.)
   character, truncated by either the end of the string, a space followed by an Arabic numeral, or
   a puncutation character, a space, and an Arabic numeral; or
3. Short titles beginning with an author's last name in mixed-case Roman characters possibly with
   accents, hyphens, and spaces, followed by a four-digit year in Arabic numerals.
"""

PREFIX_RE = re.compile(
    r"""
    ^
    (?:
        # 2a. Dotted abbreviations (e.g., "U.S.A. 2020") so Pattern 1 doesn't truncate at the first period
        (?=[A-Za-z .]*\.)
        [A-Za-z.](?:[A-Za-z .]*[A-Za-z.])?
        (?=$|\s+\d|[^\w\s]\s+\d)
    |
        # 1. All-caps acronyms with optional spaces, truncated by end, punctuation,
        #    or a space followed by digits or a word containing lowercase Latin letters
        [A-Z](?:[A-Z ]*[A-Z])?
        (?=$|[^\w\s]|\s+(?:\d|[A-Za-z]*[a-z]))
    |
        # 3. Author last name (mixed-case Roman + accents, hyphens, spaces) + 4-digit year
        (?=[A-Za-z\u00C0-\u024F -]*[a-z\u00DF-\u00F6\u00F8-\u00FF])
        [A-Za-z\u00C0-\u024F](?:[A-Za-z\u00C0-\u024F -]*[A-Za-z\u00C0-\u024F])?
        \s+\d{4}(?!\d)
    |
        # 2b. Remaining mixed-case abbreviations without periods (e.g., "Dept of Defense 2021")
        (?=[A-Za-z ]*[a-z])
        [A-Za-z](?:[A-Za-z ]*[A-Za-z])?
        (?=$|\s+\d|[^\w\s]\s+\d)
    )
    """,
    re.VERBOSE,
)


def top_prefixes(strings: list, max_count: int) -> list:
    matches = (m.group(0) for s in strings if (m := PREFIX_RE.match(s)))
    return Counter(matches).most_common(max_count)
