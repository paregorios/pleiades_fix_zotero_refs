#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Test the OSM module
"""

from datetime import timedelta
from platformdirs import user_cache_dir
from pleiades_fix_zotero_refs.osm import OSMRef
from pytest import raises
from webiquette.webi import Webi

raw_broken_ref = {
    "alternateURI": "",
    "accessURI": "http://www.openstreetmap.org/browse/way/457043065",
    "citationDetail": "Way 457043065",
    "shortTitle": "OSM",
    "bibliographicURI": "",
    "formattedCitation": "osm:way=457043065",
    "otherIdentifier": "",
    "type": "citesAsDataSource",
}
expected_fixed_ref = {
    "accessURI": "https://www.openstreetmap.org/way/457043065",
    "alternateURI": "",
    "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/BA93AHVQ",
    "citationDetail": "Way 457043065: Jerwan Aqueduct",
    "formattedCitation": (
        '<div class="csl-entry"><i>OpenStreetMap</i>. OpenStreetMap Foundation, 2004. http://www.openstreetmap.org/.</div>'
    ),  # TBD: load this from Zotero
    "otherIdentifier": "",
    "shortTitle": "OSM",
    "type": "citesAsDataSource",
}

DEFAULT_CACHE_DAYS = 90
USER_AGENT = "Pleiades Gazetteer Bibliography Fixer (2025) (+https://pleiades.stoa.org/docs/pleiades-gazetteer-bibliography-fixer-2025)"
webi = Webi(
    "api.openstreetmap.org",
    headers={"User-Agent": USER_AGENT, "From": "pleiades.admin@nyu.edu"},
    respect_robots_txt=False,
    cache_control=False,
    expire_after=timedelta(days=DEFAULT_CACHE_DAYS),
    cache_dir=str(user_cache_dir("pleiades-fix-zotero-refs")),
)


class TestOSM:
    def test_init(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert osm_ref is not None

    def test_fix(self):
        osm_ref = OSMRef(raw_broken_ref, webi=webi)
        if osm_ref.tractable():
            fixed_ref = osm_ref.fix()
            assert fixed_ref == expected_fixed_ref

    def test_good_not(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert not osm_ref.good()

    def test_tractable(self):
        osm_ref = OSMRef(raw_broken_ref)
        assert osm_ref.tractable()
