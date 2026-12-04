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


class TestTAVOIndexRef:
    def test_init_bad(self):
        ref_dict = {"key": "value"}
        with raises(ValueError):
            TAVOIndexRef(ref_dict)

    def test_init_good(self):
        ref_dict = raw_broken_ref
        ref = TAVOIndexRef(ref_dict)

    def test_check_bad(self):
        ref_dict = raw_broken_ref
        ref = TAVOIndexRef(ref_dict)
        assert ref.good() is False

    def test_check_good(self):
        ref_dict = {
            "accessURI": "http://www.worldcat.org/oclc/32624915",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/RY7UL7U8",
            "citationDetail": "volume 2, page 1262",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": '<div class="csl-entry">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Reichert, 1994. <a href="http://www.worldcat.org/oclc/32624915">http://www.worldcat.org/oclc/32624915</a>.</div>',
            "otherIdentifier": "",
            "shortTitle": "TAVO Index",
            "type": "citesAsDataSource",
        }
        ref = TAVOIndexRef(ref_dict)
        assert ref.good() is True

    def test_check_tractable(self):
        ref_dict = raw_broken_ref
        ref = TAVOIndexRef(ref_dict)
        assert ref.tractable() is True

    def test_check_untractable(self):
        # because it's already a good ref
        ref_dict = {
            "accessURI": "http://www.worldcat.org/oclc/32624915",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/RY7UL7U8",
            "citationDetail": "volume 2, page 1262",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": '<div class="csl-entry">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Wiesbaden: Reichert, 1994. http://www.worldcat.org/oclc/32624915.</div>',
            "otherIdentifier": "",
            "shortTitle": "TAVO Index",
            "type": "citesAsDataSource",
        }
        ref = TAVOIndexRef(ref_dict)
        assert ref.tractable() is False

    def test_fix(self):
        ref_dict = raw_broken_ref
        ref = TAVOIndexRef(ref_dict)
        fixed_ref = ref.fix()
        assert fixed_ref.good() is True
        assert fixed_ref.as_dict() == {
            "accessURI": "http://www.worldcat.org/oclc/32624915",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/RY7UL7U8",
            "citationDetail": "volume 1, page 100",
            "citationTypeURI": "http://purl.org/spar/cito/citesAsDataSource",
            "formattedCitation": '<div class="csl-entry">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Reichert, 1994. <a href="http://www.worldcat.org/oclc/32624915">http://www.worldcat.org/oclc/32624915</a>.</div>',
            "otherIdentifier": "",
            "shortTitle": "TAVO Index",
            "type": "citesAsDataSource",
        }
