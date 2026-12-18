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
    "alternateURI": "",
    "accessURI": "http://www.openstreetmap.org/browse/way/457043065",
    "citationDetail": "Way 457043065",
    "citationTypeURI": "http://purl.org/spar/cito/citesAsDataSource",
    "shortTitle": "OSM",
    "bibliographicURI": "",
    "formattedCitation": "osm:way=457043065",
    "otherIdentifier": "",
    "type": "citesAsDataSource",
}


class TestOSM:
    def test_init(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert osm_ref is not None

    def test_good_not(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert not osm_ref.good()

    def test_tractable(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert osm_ref.tractable()
