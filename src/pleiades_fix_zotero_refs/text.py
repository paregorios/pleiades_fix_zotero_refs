#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Text manipulation routines
"""

import textnorm


def norm_space(v: str) -> str:
    return textnorm.normalize_space(v)


def norm_unicode(v: str) -> str:
    try:
        return textnorm.normalize_unicode(v)
    except TypeError as err:
        err.add_note(f"v={v} (type: {type(v)})")
        raise err


def norm(v: str) -> str:
    try:
        return textnorm.normalize_space(textnorm.normalize_unicode(v))
    except TypeError as err:
        err.add_note(f"v={v} (type: {type(v)})")
        raise err
