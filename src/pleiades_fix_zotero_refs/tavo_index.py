#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Fix TAVO Index references
"""

from pleiades_fix_zotero_refs.base_ref import BaseRef
import re


class TAVOIndexRef(BaseRef):
    """
    A class to represent a TAVO Index reference and provide methods for checking and fixing it.

    A broken TAVO Index reference might look like this:

        {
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

    A good one should look like this:

        {
            "accessURI": "http://www.worldcat.org/oclc/32624915",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/RY7UL7U8",
            "citationDetail": "volume 2, page 1262",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": "<div class=\"csl-entry\">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Wiesbaden: Reichert, 1994. http://www.worldcat.org/oclc/32624915.</div>",
            "otherIdentifier": "",
            "shortTitle": "TAVO Index",
            "type": "citesAsDataSource" (or could be "seeFurther")
        }
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the TAVOIndexRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.
        """
        super().__init__(ref_dict)
        self._rx_citation_detail = re.compile(r"volume \d+, page \d+")
        self._formatted_citation = '<div class="csl-entry">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Reichert, 1994. <a href="http://www.worldcat.org/oclc/32624915">http://www.worldcat.org/oclc/32624915</a>.</div>'

    def good(self) -> bool:
        """
        Check if the reference is good (i.e., not broken).

        :return: True if the reference is good, False otherwise.

        Criteria:
        - accessURI == "http://www.worldcat.org/oclc/32624915"
        - alternateURI == ""
        - bibliographicURI == "https://www.zotero.org/groups/pleiades/items/RY7UL7U8"
        - citationDetail looks like "volume 2, page 1262"
        - formattedCitation == whatever Zotero generates from the API
        - otherIdentifier == ""
        - shortTitle == "TAVO Index"
        - type in {"citesAsDataSource", "seeFurther"}
        """
        return (
            self._raw_ref_dict.get("accessURI")
            == "http://www.worldcat.org/oclc/32624915"
            and self._raw_ref_dict.get("alternateURI") == ""  # type: ignore
            and self._raw_ref_dict.get("bibliographicURI") == "https://www.zotero.org/groups/pleiades/items/RY7UL7U8"  # type: ignore
            and self._rx_citation_detail.match(self._raw_ref_dict.get("citationDetail", ""))  # type: ignore
            and self._raw_ref_dict.get("formattedCitation", "") == self._formatted_citation  # type: ignore
            and self._raw_ref_dict.get("otherIdentifier") == ""  # type: ignore
            and self._raw_ref_dict.get("shortTitle") == "TAVO Index"  # type: ignore
            and self._raw_ref_dict.get("type") in {"citesAsDataSource", "seeFurther"}  # type: ignore
        )
