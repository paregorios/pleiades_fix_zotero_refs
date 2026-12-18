#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Test the OSM module
"""

from pleiades_fix_zotero_refs.osm import OSMRef
from pytest import raises

raw_broken_ref = {
    "accessURI": "",
    "alternateURI": "",
    "bibliographicURI": "http://www.worldcat.org/oclc/32624915",
    "citationDetail": "",
    "citationTypeURI": "http://purl.org/spar/cito/cites",
    "formattedCitation": "TAVO Index (Vol. 1, p. 100)",
    "otherIdentifier": " ",
    "shortTitle": "",
    "type": "cites",
}


class TestOSM:
    def test_init(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert osm_ref is not None
