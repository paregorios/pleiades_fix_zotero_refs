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
import xml.etree.ElementTree as ET

from pleiades_fix_zotero_refs.base_ref import BaseRef
import re
import regex
from pleiades_fix_zotero_refs.text import norm_space, norm
from urllib.parse import urlsplit
from webiquette.webi import Webi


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

    def __init__(self, ref_dict: dict, webi: Webi | None = None):
        """
        Initialize the OSMRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.

        Criteria for a good reference:
        """

        super().__init__(ref_dict)
        self._webi = webi

        # a dictionary matching fieldnames in the ref to regular expressions for good values
        self._rxx_good = {
            "accessURI": re.compile(
                r"^https://www\.openstreetmap\.org/(node|way|relation)/\d+$"
            ),
            "citationDetail": re.compile(r"^(Node|Way|Relation): .+ \(\d+\)$"),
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

        self._values_default["bibliographicURI"] = (
            "https://www.zotero.org/groups/pleiades/items/BA93AHVQ"
        )
        self._values_default["formattedCitation"] = (
            '<div class="csl-entry"><i>OpenStreetMap</i>. OpenStreetMap Foundation, 2004. http://www.openstreetmap.org/.</div>'
        )
        self._values_default["shortTitle"] = "OSM"
        self._values_default["type"] = "citesAsDataSource"

    def _fix_access_uri(self, value) -> str:
        if hasattr(self, "_fixed_access_uri"):
            return self._fixed_access_uri
        rx = self._rxx_tractable["accessURI"]
        m = rx.fullmatch(value)
        if m:
            osmtype = m.group("osmtype")
            osmid = m.group("osmid")
            self._fixed_access_uri = f"https://www.openstreetmap.org/{osmtype}/{osmid}"
            return self._fixed_access_uri
        else:
            raise RuntimeError("Unable to fix access URI")

    def _fix_citation_detail(self, value) -> str:
        if self._webi is None:
            raise RuntimeError(f"Cannot fix citation detail without Webi instance")
        gui_uri = self._fix_access_uri(self._raw_ref_dict["accessURI"])
        rx = self._rxx_tractable["accessURI"]
        m = rx.fullmatch(gui_uri)
        if m:
            osmtype = m.group("osmtype")
            osmid = m.group("osmid")
            api_uri = f"https://api.openstreetmap.org/api/0.6/{osmtype}/{osmid}"
        else:
            raise RuntimeError("Unable to build OSM API URI")
        r = self._webi.get(api_uri)
        if r.status_code != 200:
            r.raise_for_status()
        xml = r.text
        # pretty-print the xml to a string for debugging purposes
        root = ET.fromstring(xml)
        pretty_xml = ET.tostring(root, encoding="unicode", method="xml")
        logger = logging.getLogger("OSMRef._fix_citation_detail")
        logger.debug("Pretty-printed OSM XML:\n%s", pretty_xml)
        # try to extract the value of the "v" attribute on any <tag k="name:en"> element

        name_candidates = []
        for name_tag in ["name:en", "name", "name:*"]:
            name = None
            for tag in root.findall(f".//tag[@k='{name_tag}']"):
                name = tag.attrib.get("v")
                if name:
                    name = norm(name)
                    # test the name to see if it only contains Latin letters including diacritics       , spaces, or punctuation

                    if name not in name_candidates:
                        name_candidates.append(name)
                        name = None
        latin_name_candidates = [
            n
            for n in name_candidates
            if regex.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ\s\p{P}]+", n)
        ]
        if latin_name_candidates:
            name = latin_name_candidates[0]
        elif name_candidates:
            name = name_candidates[0]
        else:
            name = None
        if name:
            citation_detail = f"{osmtype.title()} {osmid}: {name}"
        else:
            citation_detail = f"{osmtype.title()} {osmid}"
        return citation_detail
