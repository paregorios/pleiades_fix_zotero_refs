import re
from collections import Counter

PREFIX_RE = re.compile(
    r"""
    ^
    (?:
        # 3. Author last name (mixed-case Roman + accents, hyphens, spaces) + 4-digit year
        (?=[A-Za-z\u00C0-\u024F -]*[a-z\u00DF-\u00F6\u00F8-\u00FF])
        [A-Za-z\u00C0-\u024F](?:[A-Za-z\u00C0-\u024F -]*[A-Za-z\u00C0-\u024F])?
        \s+\d{4}(?!\d)
    |
        # 2. Mixed-case abbreviations with spaces and periods (must contain a period or lowercase)
        (?=[A-Za-z .]*[a-z.])
        [A-Za-z.](?:[A-Za-z .]*[A-Za-z.])?
        (?=$|\s+\d|[^\w\s]\s+\d)
    |
        # 1. All-caps acronyms with optional internal spaces
        [A-Z](?:[A-Z ]*[A-Z])?
        (?=$|[^\w\s]|\s+\d)
    )
    """,
    re.VERBOSE,
)


def top_prefixes(strings: list, max_count: int) -> list:
    matches = (m.group(0) for s in strings if (m := PREFIX_RE.match(s)))
    return Counter(matches).most_common(max_count)
