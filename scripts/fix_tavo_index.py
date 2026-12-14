#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Fix known bad TAVO Index references
"""

from airtight.cli import configure_commandline
import json
import logging
from pathlib import Path
from pleiades_fix_zotero_refs.tavo_index import TAVOIndexRef
from pprint import pformat
import sys

logger = logging.getLogger(__name__)

DEFAULT_LOG_LEVEL = logging.WARNING
DEFAULT_PDATA_DIR = Path("../pleiades.datasets/data/json/").resolve()
DEFAULT_INPUT_FILE = Path(
    "../pleiades.datasets/data/references_missing_zotero/tavo.json"
).resolve()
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
        "-i",
        "--input",
        str(DEFAULT_INPUT_FILE),
        "input file path (JSON)",
        False,
    ],
    [
        "-o",
        "--output",
        str(Path("~/scratch/tavo_fixed.json").expanduser().resolve()),
        "output file path (JSON)",
        False,
    ],
    ["-m", "--max", -1, "max number of refs to change (-1 means no limit)", False],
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
    input_file_path = Path(kwargs["input"]).expanduser().resolve()
    if not input_file_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_file_path}")
    with open(input_file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    pdata_file_root = input_file_path.parent.parent / "json"
    ref_count = 0
    good_count = 0
    intractable_count = 0
    fixed_count = 0
    ref_replacements = {}
    for ref_meta in data.values():
        puri = ref_meta["puri"]
        ref_num = int(ref_meta["ref_num"])
        p_id_path = puri.split("/places/")[-1]
        try:
            pid, obj_id = p_id_path.split("/")
        except ValueError:
            pid = p_id_path
            obj_id = None
        finally:
            try:
                str(int(pid)) == pid  # type: ignore
            except ValueError:
                raise ValueError(f"pid is not an integer: {pid}")  # type: ignore
        blob_levels = list(pid)[: len(pid) - 2]
        pjson_path = pdata_file_root.joinpath(*blob_levels, pid + ".json")
        total_ref_count = -1
        if not pjson_path.exists():
            raise FileNotFoundError(f"Blob file not found: {pjson_path}")
        with open(pjson_path, "r", encoding="utf-8") as f:
            pdata = json.load(f)
        if obj_id is None:
            ref_dict = pdata["references"][ref_num]
            total_ref_count = len(pdata["references"])
        else:
            ref_dict = None
            for idx in ["locations", "names", "connections"]:
                objects = [o for o in pdata[idx] if o["id"] == obj_id]
                if objects:
                    ref_dict = objects[0]["references"][ref_num]
                    total_ref_count = len(objects[0]["references"])
                    break
        if ref_dict is None:
            raise RuntimeError(
                f"Reference not found for puri {puri} and ref_num {ref_num}"
            )
        ref = TAVOIndexRef(ref_dict)
        ref_count += 1
        if ref.good():
            good_count += 1
            logger.info(
                f"Reference is already good for puri {puri} and ref_num {ref_num}"
            )
            continue
        if not ref.tractable():
            intractable_count += 1
            logger.warning(
                f"Reference is not tractable for puri {puri} and ref_num {ref_num}: '{ref._raw_ref_dict['formattedCitation']}'"
            )
            continue
        fixed_ref = ref.fix()
        just_the_ref = fixed_ref.as_dict()
        del just_the_ref["citationTypeURI"]
        ref_replacements[p_id_path] = {
            "total_ref_count": total_ref_count,
            "ref_num": ref_num,
            "fixed_ref": fixed_ref.as_dict(),
        }
        fixed_count += 1
        if kwargs["max"] != -1:
            if fixed_count >= kwargs["max"]:
                print(f"Maximum limit {fixed_count} reached.")
                break

    print(f"Processed {ref_count} references.")
    print(f"Good: {good_count}, Intractable: {intractable_count}, Fixed: {fixed_count}")
    output_path = Path(kwargs["output"]).expanduser().resolve()
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(ref_replacements, f, ensure_ascii=False, indent=2)
    print(f"Wrote replacements to {output_path}")
    sys.exit(EXIT_SUCCESS)  # if error, sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main(
        **configure_commandline(
            OPTIONAL_ARGUMENTS, POSITIONAL_ARGUMENTS, DEFAULT_LOG_LEVEL
        )
    )
