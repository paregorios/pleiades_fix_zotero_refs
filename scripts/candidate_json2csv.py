#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Convert a JSON file created by get_candidates.py to CSV suitable for human review
"""

from airtight.cli import configure_commandline
import csv
import json
import logging
from pathlib import Path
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
]
POSITIONAL_ARGUMENTS = [
    # each row is a list with 3 elements: name, type, help
    ["input", str, "path to input json file"],
    ["output", str, "path to output directory for csv"],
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
    infile_path = Path(kwargs["input"]).expanduser().resolve()
    with open(infile_path, "r", encoding="utf-8") as f:
        candidates = json.load(f)
    outdir_path = Path(kwargs["output"]).expanduser().resolve()
    if not outdir_path.is_dir():
        raise ValueError(
            f"Expected path to an existing directory but {outdir_path} is not that."
        )
    outfile_path = outdir_path / (infile_path.stem + ".csv")
    if outfile_path.exists():
        if outfile_path.is_file():
            bak_path = outfile_path.parent / (outfile_path.name + ".bak")
            outfile_path.rename(bak_path)
        else:
            raise FileExistsError(
                f"Non-file type object already exists at {outfile_path} and cannot be moved"
            )
    with open(outfile_path, "w", encoding="utf-8") as f:
        fieldnames = ["puri", "refindex"]
        metanames = set()
        for metadata in candidates.values():
            metanames.update(metadata.keys())
        metanames = sorted(metanames)
        fieldnames.extend(metanames)
        writer = csv.DictWriter(f, fieldnames)
        writer.writeheader()
        for composite_id, metadata in candidates.items():
            try:
                pid, subid = composite_id.split("/", 1)
            except ValueError:
                pid, refindex = composite_id.split(":", 1)
                subid = ""
            else:
                subid, refindex = subid.split(":", 1)
            puri = f"https://pleiades.stoa.org/places/{pid}"
            if subid:
                puri += f"/{subid}"
            d = {
                "puri": puri,
                "refindex": refindex,
            }
            for metaid in metanames:
                d[metaid] = ""
            for metaid, metadatum in metadata.items():
                d[metaid] = metadatum
            writer.writerow(d)
    logger.info(f"Wrote results to {outfile_path}")
    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
