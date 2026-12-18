#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Fix OSM references
"""

import logging
from pleiades_fix_zotero_refs.base_ref import BaseRef
import re


class OSMRef(BaseRef):
    """
    A class to represent an OSM reference and provide methods for checking and fixing it.

    A broken OSM reference might look like this:
    {
        "access_uri": "https://www.openstreetmap.org/browse/way/942755566", # WRONG: includes "browse"
        "alternateURI": "",
        "bibliographic_uri": "", # WRONG: this cannot be empty
        "citationDetail": "Way 457043065", # doesn't match the access_uri way
        "formattedCitation": "osm:way=457043065", # WRONG: should be full citation for OSM website
        "otherIdentifier": "",
        "shortTitle": "OSM",
        "type": "citesAsDataSource"
    }

    A valid, corresponding OSM reference should look like this:

    {
        "accessURI": "https://www.openstreetmap.org/way/942755566",
        "alternateURI": "",
        "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/BA93AHVQ",
        "citationDetail": "Way: Kraneion Basilica (942755566)",
        "formattedCitation": "", # TBD: load this from Zotero
        "otherIdentifier": "",
        "shortTitle": "OSM",
        "type": "citesAsDataSource"
    }
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the OSMRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.

        Criteria for a good reference:
        """

        super().__init__(ref_dict)

        # a dictionary matching fieldnames in the ref to regular expressions for good values
        self._rxx_good = {
            "accessURI": re.compile(
                r"^https://www\.openstreetmap\.org/(node|way|relation)/\d+$"
            )
        }
        # a dictionary matching fieldnames in the ref to expected good values (i.e., constants)
        self._values_good = {
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/BA93AHVQ",
        }
        # a dictionary matching fieldnames in the ref to regular expressions that indicate the ref
        # is likely repairable (i.e., "tractable")
        self._rxx_tractable = {
            "accessURI": re.compile(
                r"^https?://www\.openstreetmap\.org/(browse/)?(?P<osmtype>node|way|relation)/(?P<osmid>\d+).*$"
            )
        }
        # a dictionary matching fieldnames in the ref to expected tractable values (i.e., constants)
        self._values_tractable = {}
