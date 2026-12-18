#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Get candidate references and write corresponding data to JSON file
"""

from airtight.cli import configure_commandline
from datetime import datetime
import json
import logging
from os import environ
from pathlib import Path
from pleiades_fix_zotero_refs.query import QueryRS, Rule, RuleSet, CompoundQueryRS
from platformdirs import user_cache_path, user_documents_path
import re
from slugify import slugify
import sys
from pleiades_fix_zotero_refs.text import norm

logger = logging.getLogger(__name__)

DEFAULT_LOG_LEVEL = logging.WARNING
pjson_dir = environ.get("PDATA_DIR")
DEFAULT_OUTPUT_PATH = Path(pjson_dir).parent.parent / "data/references_missing_zotero"  # type: ignore
# DEFAULT_OUTPUT_PATH = (
#     user_documents_path().parent
#     / f"scratch/pleiades_fix_zotero_refs/{datetime.now().strftime("%Y-%m-%d")}/"
# )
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
    ["-o", "-output", str(DEFAULT_OUTPUT_PATH), "where to put json output", False],
]
POSITIONAL_ARGUMENTS = [
    # each row is a list with 3 elements: name, type, help
    ["short_title", str, "short title to seek"]
]

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def main(**kwargs):
    """
    main function
    """
    output_dir_path = Path(kwargs["output"]).expanduser().resolve()
    logger.info(f"Setting up output directory at {output_dir_path}")
    if not output_dir_path.exists():
        output_dir_path.mkdir(parents=True)
    elif not output_dir_path.is_dir:
        raise FileExistsError(
            f"output dir path exists and is not a directory: {output_dir_path}"
        )

    index_path = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)
    short_title = norm(kwargs["short_title"])

    # ======================================================================
    # define special queries for specific short titles
    # ======================================================================
    special_queries = {}

    # ----------------------------------------------------------------------
    # OpenStreetMap
    # ----------------------------------------------------------------------
    rule_sets = {}

    # access_uri must point to something on open street map
    r1 = Rule("valid", "url")
    r2 = Rule("contains", "www.openstreetmap.org")
    rs = RuleSet()
    rs.append_rule(r1, "AND")
    rs.append_rule(r2, "AND")
    rule_sets["access_uri"] = rs

    # bibliographic_uri must not be the proper Pleiades Zotero URI for OpenStreetMap
    r1 = Rule(
        "fullmatch",
        re.compile(r"https://www.zotero.org/groups/pleiades/items/BA93AHVQ"),
    )
    rs = RuleSet()
    rs.append_rule(r1, "NOT")
    rule_sets["bibliographic_uri"] = rs

    special_queries["OSM"] = QueryRS(
        rule_sets=rule_sets,
        index=index,
    )

    # ----------------------------------------------------------------------
    # Ptolemy
    # ----------------------------------------------------------------------

    # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
    zotids = [
        "2AUSPQIZ",
        "56UMLU8H",
        "8KUG83QQ",
        "CIMP3SHE",
        "FEKS67M3",
    ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
    zot_rules = [
        Rule(
            "fullmatch",
            re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
        )
        for zotid in zotids
    ]
    rs_zoturis = RuleSet()
    for zr in zot_rules:
        rs_zoturis.append_rule(zr, "NOT")

    # short_title
    rule_sets = {}
    r1 = Rule("fullmatch", re.compile(r"Ptol\.?"))
    r2 = Rule("fullmatch", re.compile(r"Ptol\.?\s*.+"))
    r3 = Rule("fullmatch", re.compile(r"Ptolemy.*"))
    rs = RuleSet()
    rs.append_rule(r1, "AND")
    rs.append_rule(r2, "OR")
    rs.append_rule(r3, "OR")
    rule_sets["bibliographic_uri"] = rs_zoturis
    rule_sets["short_title"] = rs
    qrs_a = QueryRS(rule_sets=rule_sets, index=index)

    # formatted_citation
    rule_sets = {}
    r1 = Rule("fullmatch", re.compile(r"Ptol\.?"))
    r2 = Rule("fullmatch", re.compile(r"Ptol\.?\s*.+"))
    r3 = Rule("fullmatch", re.compile(r"Ptolemy.*"))
    rs = RuleSet()
    rs.append_rule(r1, "AND")
    rs.append_rule(r2, "OR")
    rs.append_rule(r3, "OR")
    rule_sets["bibliographic_uri"] = rs_zoturis
    rule_sets["formatted_citation"] = rs
    qrs_b = QueryRS(rule_sets=rule_sets, index=index)

    # citation_detail
    rule_sets = {}
    r1 = Rule("fullmatch", re.compile(r"Ptol\.?"))
    r2 = Rule("fullmatch", re.compile(r"Ptol\.?\s*.+"))
    r3 = Rule("fullmatch", re.compile(r"Ptolemy.*"))
    rs = RuleSet()
    rs.append_rule(r1, "AND")
    rs.append_rule(r2, "OR")
    rs.append_rule(r3, "OR")
    rule_sets["bibliographic_uri"] = rs_zoturis
    rule_sets["citation_detail"] = rs
    qrs_c = QueryRS(rule_sets=rule_sets, index=index)

    cqrs = CompoundQueryRS()
    cqrs.append_query_rs(qrs_a, "AND")
    cqrs.append_query_rs(qrs_b, "OR")
    cqrs.append_query_rs(qrs_c, "OR")

    special_queries["Ptol."] = cqrs

    # ----------------------------------------------------------------------
    # otherwise use default query
    # ----------------------------------------------------------------------
    try:
        q = special_queries[short_title]
    except KeyError:
        rule_sets = {}
        r = Rule("startswith", short_title)
        rs = RuleSet()
        rs.append_rule(r, "AND")
        rule_sets["formatted_citation"] = rs
        r = Rule(
            "fullmatch",
            re.compile(r"https://www.zotero.org/groups/pleiades/items/[A-Z0-9]{8}"),
        )
        rs = RuleSet()
        rs.append_rule(r, "NOT")
        rule_sets["bibliographic_uri"] = rs
        q = QueryRS(
            rule_sets=rule_sets,
            index=index,
        )

    results = q.run()
    linked_results = dict()
    for combined_id, result in results.items():
        linked_results[combined_id] = result
        obj_id, ref_num = combined_id.split(":")
        linked_results[combined_id][
            "puri"
        ] = f"https://pleiades.stoa.org/places/{obj_id}"
        linked_results[combined_id]["ref_num"] = ref_num
    output_path = output_dir_path / (slugify(short_title) + ".json")
    if output_path.exists():
        bak_path = output_path.parent / (output_path.name + ".bak")
        output_path.rename(bak_path)
        logger.info(f"moved existing {output_path.name} to {bak_path.name}")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(linked_results.items())), f, ensure_ascii=False, indent=2)
    logger.info(f"Wrote results to {output_path}")

    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
