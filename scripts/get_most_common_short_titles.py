#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Get the most common short titles in short-titles index
"""

from airtight.cli import configure_commandline
import json
import logging
from platformdirs import user_cache_path
from pleiades_fix_zotero_refs.prefixes import top_prefixes
from pprint import pformat, pprint
import re
import sys

logger = logging.getLogger(__name__)

DEFAULT_LOG_LEVEL = logging.WARNING
OPTIONAL_ARGUMENTS = [
    [
        "-l",
        "--loglevel",
        "NOTSET",
        "desired logging level ("
        + "case-insensitive string: DEBUG, INFO, WARNING, or ERROR",
        False,
    ],
    ["-v", "--verbose", False, "verbose output (logging level == INFO)", False],
    [
        "-w",
        "--veryverbose",
        False,
        "very verbose output (logging level == DEBUG)",
        False,
    ],
    ["-m", "--max", 10, "maximum number of short titles", False],
]
POSITIONAL_ARGUMENTS = [
    # each row is a list with 3 elements: name, type, help
]

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def main(**kwargs):
    """
    main function
    """
    # logger = logging.getLogger(sys._getframe().f_code.co_name)
    # code here
    # when all is done and goes well
    index_path = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)
    fcit_keys = list(index["formattedCitation"].keys())
    omit_starts = [
        "<div",
        "osm:",
        "Wikipedia: the free encyclopedia that anyone can edit",
        "Kiesling, Brady. ToposText – a Reference Tool for Greek Civilization",
        "Wikipedia: L’enciclopedia libera e collaborativa (2001-)",
    ]
    for omit in omit_starts:
        fcit_keys = [k for k in fcit_keys if not k.startswith(omit)]
    top = top_prefixes(fcit_keys, kwargs["max"])
    logger.debug(f"top prefixes (raw): {pformat(top, indent=2)}")
    specials = {
        "TIR": re.compile(r"(TIR [A-Za-z]+).*"),
        "CAG": re.compile(r"(CAG [\d\/]+).*"),
        "CAGR": re.compile(r"(CAGR \d+).*"),
        "CIL": re.compile(r"(CIL (\d+|[IVX]+)).*"),
        "IK": re.compile(r"(IK \d+).*"),
        "TIB": re.compile(r"(TIB [A-Za-z]+).*"),
        "C": re.compile(r"(C-D).*"),
        "TM GEO ID": re.compile(r"(TM).*"),
    }
    for s_k, s_rx in specials.items():
        target = [st for st in top if st[0] == s_k]
        if not target:
            continue
        if len(target) > 1:
            raise RuntimeError(
                f"bad targets {target} for s_k='{s_k}';\ntop:{pformat(top, indent=2)}"
            )
        logger.debug(f"processing target for s_k='{s_k}': {pformat(target, indent=2)}")
        these_matches = dict()
        for formatted_citation in [k for k in fcit_keys if k.startswith(s_k)]:
            m = s_rx.fullmatch(formatted_citation)
            if m:
                this_st = m.group(1)
                try:
                    these_matches[this_st]
                except KeyError:
                    logger.debug(f"found first match for s_k='{s_k}': {this_st}")
                    these_matches[this_st] = 0
                finally:
                    these_matches[this_st] += 1
        if not (these_matches):
            logger.debug(f"no matches for s_k='{s_k}'")
            continue
        logger.debug(
            f"Got matches for {len(these_matches)} corresponding short titles: {pformat(list(these_matches.keys()))}"
        )
        i = 0
        for st in top:
            if st[0] == s_k:
                break
            i += 1
        logger.debug(
            f"removing {top[i]} from top and replacing with {pformat(list(these_matches.keys()))}"
        )
        del top[i]
        top.extend(
            [(this_st, this_count) for this_st, this_count in these_matches.items()]
        )
        top_dict = {}
        for this_st, this_count in top:
            try:
                top_dict[this_st] += this_count
            except KeyError:
                top_dict[this_st] = this_count
        top = [(this_st, this_count) for this_st, this_count in top_dict.items()]
    top = sorted(top, key=lambda x: x[1], reverse=True)[: kwargs["max"]]
    print(json.dumps(top, ensure_ascii=False, indent=2))
    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
