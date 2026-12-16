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
from pleiades_fix_zotero_refs.query import Query
from platformdirs import user_cache_path, user_documents_path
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
    # logger = logging.getLogger(sys._getframe().f_code.co_name)
    # code here
    # when all is done and goes well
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
    special_queries = {
        "OSM": Query(
            index=index,
            access_uri={"contains": "www.openstreetmap.org"},
            bibliographic_uri={"zoturi": "invalid"},
        )
    }
    try:
        q = special_queries[short_title]
    except KeyError:
        q = Query(
            index=index,
            formatted_citation={"startswith": short_title},
            bibliographic_uri={"zoturi": "invalid"},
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
