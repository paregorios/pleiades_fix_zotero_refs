#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Test the geonames module."""

from pleiades_fix_zotero_refs.geonames import GeoNamesRef
from pytest import raises

raw_broken_ref = {
    "accessURI": "http://www.geonames.org/10378389/tempio-di-nettuno.html",
    "alternateURI": "",
    "bibliographicURI": "",
    "citationDetail": "",
    "citationTypeURI": "http://purl.org/spar/cito/citesAsRelated",
    "formattedCitation": "GeoNames 10378389",
    "otherIdentifier": " ",
    "shortTitle": "",
    "type": "citesAsRelated",
}


class TestGeoNamesRef:
    def test_init_bad(self):
        ref_dict = {"key": "value"}
        with raises(ValueError):
            GeoNamesRef(ref_dict)

    def test_init_good(self):
        ref_dict = raw_broken_ref
        ref = GeoNamesRef(ref_dict)

    def test_check_bad(self):
        ref_dict = raw_broken_ref
        ref = GeoNamesRef(ref_dict)
        assert ref.good() is False

    def test_check_good(self):
        ref_dict = {
            "accessURI": "https://www.geonames.org/10378389/tempio-di-nettuno.html",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/2533/items/IIFE4W6M",
            "citationDetail": "10378389: Tempio di Nettuno",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": '<div class="csl-entry">Marc Wick, and Christophe Boutreux. <i>GeoNames</i>, 2005. https://www.geonames.org/.</div>',
            "otherIdentifier": "",
            "shortTitle": "GeoNames",
            "type": "citesAsRelated",
        }

        ref = GeoNamesRef(ref_dict)
        assert ref.good() is True

    def test_check_tractable(self):
        ref_dict = raw_broken_ref
        ref = GeoNamesRef(ref_dict)
        assert ref.tractable() is True

    def test_check_untractable(self):
        # because it's already a good ref
        ref_dict = {
            "accessURI": "http://www.geonames.org/10378389/tempio-di-nettuno.html",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/2533/items/IIFE4W6M",
            "citationDetail": "10378389: Tempio di Nettuno",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": '<div class="csl-entry">Marc Wick, and Christophe Boutreux. <i>GeoNames</i>, 2005. https://www.geonames.org/.</div>',
            "otherIdentifier": "",
            "shortTitle": "GeoNames",
            "type": "citesAsRelated",
        }
        ref = GeoNamesRef(ref_dict)
        assert ref.tractable() is False

    def test_fix(self):
        ref_dict = raw_broken_ref
        ref = GeoNamesRef(ref_dict)
        fixed_ref = ref.fix()
        assert fixed_ref.good() is True
        assert fixed_ref.as_dict() == {
            "accessURI": "http://www.geonames.org/10378389/tempio-di-nettuno.html",
            "alternateURI": "",
            "bibliographicURI": "",
            "citationDetail": "",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": "",
            "otherIdentifier": "",
            "shortTitle": "GeoNames",
            "type": "citesAsRelated",
        }
