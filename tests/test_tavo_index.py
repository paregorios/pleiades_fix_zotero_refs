#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Test the tavo_index module."""

from pleiades_fix_zotero_refs.tavo_index import TAVOIndexRef
from pytest import raises


class TestTAVOIndexRef:
    def test_init_bad(self):
        ref_dict = {"key": "value"}
        with raises(ValueError):
            TAVOIndexRef(ref_dict)
