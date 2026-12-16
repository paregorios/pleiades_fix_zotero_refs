#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Run reports for top short titles and candidate references
"""

from airtight.cli import configure_commandline
import json
import logging
from os import environ
from pathlib import Path
import subprocess
import sys

logger = logging.getLogger(__name__)
pjson_dir = environ.get("PDATA_DIR")
DEFAULT_OUTPUT_PATH = Path(pjson_dir).parent.parent / "data/references_missing_zotero/most_common_short_titles.json"  # type: ignore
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
    [
        "-o",
        "-output",
        str(DEFAULT_OUTPUT_PATH),
        "where to put json output for most common short titles",
        False,
    ],
    ["-m", "--max", 10, "maximum number of short titles", False],
]
POSITIONAL_ARGUMENTS = [
    # each row is a list with 3 elements: name, type, help
]

EXIT_SUCCESS = 0
EXIT_ERROR = 1

FORCE = ["TAVO", "ItAnt", "TIB Kilikien", "OSM"]


def main(**kwargs):
    """
    main function
    """
    # logger = logging.getLogger(sys._getframe().f_code.co_name)
    # code here
    # when all is done and goes well
    output_path = Path(kwargs["output"]).expanduser().resolve()
    with open(output_path, "w", encoding="utf-8") as f:
        subprocess.run(
            [
                sys.executable,
                "scripts/get_most_common_short_titles.py",
                "-m",
                str(kwargs["max"]),
            ],
            check=True,
            stdout=f,
        )
    with open(output_path, "r", encoding="utf-8") as f:
        top_short_titles = json.load(f)
    for st, count in top_short_titles:
        subprocess.run(
            [
                sys.executable,
                "scripts/get_candidates.py",
                st,
            ],
            check=True,
        )
    for st in FORCE:
        subprocess.run([sys.executable, "scripts/get_candidates.py", st], check=True)
    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
