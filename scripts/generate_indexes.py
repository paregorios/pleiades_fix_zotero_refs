#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Generate Indexes
This script creates a group of JSON files that index all the references in the current dataset.
"""

from airtight.cli import configure_commandline
import json
import logging
import os
from pathlib import Path
from platformdirs import user_cache_path
import sys
from pleiades_fix_zotero_refs.text import norm
from pprint import pformat

logger = logging.getLogger(__name__)


class SetEncoder(json.JSONEncoder):
    def default(self, obj):  # type: ignore
        if isinstance(obj, set):
            return list(obj)
        return json.JSONEncoder.default(self, obj)


DEFAULT_LOG_LEVEL = logging.WARNING
DEFAULT_OUTPUT = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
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
    ["-o", "--output", str(DEFAULT_OUTPUT), "path to output", False],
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
    indexes = dict()
    keys = [
        "shortTitle",
        "bibliographicURI",
        "formattedCitation",
        "citationDetail",
        "accessURI",
    ]
    for k in keys:
        indexes[k] = dict()

    pdata_dir_path = os.environ.get("PDATA_DIR")
    if pdata_dir_path is None:
        raise RuntimeError(f"get environment variable PDATA_DIR returned None")
    pdata_dir_path = Path(pdata_dir_path).resolve()
    for directory, dirnames, filenames in pdata_dir_path.walk():
        for fname in [f for f in filenames if f.endswith(".json")]:
            fpath = directory / fname
            with open(fpath, "r", encoding="utf-8") as f:
                place_data = json.load(f)
                pid = place_data["id"]
                for i, r in enumerate(place_data["references"]):
                    for k in keys:
                        raw_v = r[k]
                        v = norm(raw_v)
                        try:
                            indexes[k][v]
                        except KeyError:
                            indexes[k][v] = dict()
                        finally:
                            try:
                                indexes[k][v][pid]
                            except KeyError:
                                indexes[k][v][pid] = set()
                            finally:
                                indexes[k][v][pid].add(i)
                for subk in ["locations", "names", "connections"]:
                    for obj in place_data[subk]:
                        obj_id = obj["id"]
                        full_id = "/".join((pid, obj_id))
                        for i, r in enumerate(obj["references"]):
                            for k in keys:
                                raw_v = r[k]
                                if raw_v == 30478:
                                    raw_v = "30478"  # ??? it's the only one that's like this
                                try:
                                    v = norm(raw_v)
                                except Exception as exp:
                                    msg = f"\npid: {pid}\nobject id: {obj_id}\nreference i: {i}\nreference: {pformat(r, indent=2)}"
                                    raise RuntimeError(msg) from exp
                                try:
                                    indexes[k][v]
                                except KeyError:
                                    indexes[k][v] = dict()
                                finally:
                                    try:
                                        indexes[k][v][full_id]
                                    except KeyError:
                                        indexes[k][v][full_id] = set()
                                    finally:
                                        indexes[k][v][full_id].add(i)
    # print(json.dumps(indexes, indent=2, ensure_ascii=False, cls=SetEncoder))

    # print(f"unique bibliographicURIs: {len(indexes["bibliographicURI"])}")
    # print(
    #    f"references with blank bibliographicURIs: {len(indexes["bibliographicURI"][""])}"

    # )

    outpath = Path(kwargs["output"]).expanduser().resolve()
    if not outpath.parent.is_dir():
        outpath.parent.mkdir(parents=True, exist_ok=True)
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(indexes, f, ensure_ascii=False, indent=True, cls=SetEncoder)
    print(f"Wrote indexes to {outpath}")
    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
