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
        self._rx_citation_detail_good = re.compile(r"volume \d+, page \d+")
        # TAVO Index (Vol. 1, p. 100)
        self._rx_citation_detail_tractable = re.compile(
            r"TAVO Index \(Vol\. (?P<volume>\d+), p\. (?P<page>\d+)\)"
        )
        self._formatted_citation = '<div class="csl-entry">Siewert-Mayer, Beate, Horst Kopp, and Wolfgang Röllig. <i>Tübinger Atlas des Vorderen Orients: Register zu den Karten = general index</i>. Reichert, 1994. <a href="http://www.worldcat.org/oclc/32624915">http://www.worldcat.org/oclc/32624915</a>.</div>'

    def fix(self) -> TAVOIndexRef:
        """
        Fix the reference if it is tractable.

        :return: A new TAVOIndexRef object with the fixed reference.
        :raises RuntimeError: If the reference is not tractable or already good.
        """
        if self.good():
            raise RuntimeError("Reference is already good and does not need fixing.")
        if not self.tractable():
            raise RuntimeError("Reference is not tractable and cannot be fixed.")

        match = self._rx_citation_detail_tractable.match(
            self._raw_ref_dict["formattedCitation"]
        )
        if match:
            volume = match.group("volume")
            page = match.group("page")
        else:
            raise RuntimeError(
                f"Could not extract volume and page from formattedCitation: {self._raw_ref_dict['formattedCitation']}"
            )

        fixed_ref_dict = {
            "accessURI": "http://www.worldcat.org/oclc/32624915",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/pleiades/items/RY7UL7U8",
            "citationDetail": f"volume {volume}, page {page}",
            "citationTypeURI": "http://purl.org/spar/cito/citesAsDataSource",
            "formattedCitation": self._formatted_citation,
            "otherIdentifier": "",
            "shortTitle": "TAVO Index",
            "type": "citesAsDataSource",
        }
        new_ref = TAVOIndexRef(fixed_ref_dict)
        if not new_ref.good():
            raise RuntimeError(
                f"Fixed reference is not good for some reason: {new_ref._raw_ref_dict}"
            )
        return new_ref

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
            self._raw_ref_dict["accessURI"] == "http://www.worldcat.org/oclc/32624915"
            and self._raw_ref_dict["alternateURI"] == ""
            and self._raw_ref_dict["bibliographicURI"]
            == "https://www.zotero.org/groups/pleiades/items/RY7UL7U8"
            and self._rx_citation_detail_good.match(
                self._raw_ref_dict.get("citationDetail", "")
            )
            is not None
            and self._raw_ref_dict.get("formattedCitation", "")
            == self._formatted_citation
            and self._raw_ref_dict["otherIdentifier"] == ""
            and self._raw_ref_dict["shortTitle"] == "TAVO Index"
            and self._raw_ref_dict["type"] in {"citesAsDataSource", "seeFurther"}
        )

    def tractable(self) -> bool:
        """
        Check if the reference is tractable (i.e., can be fixed).

        :return: True if the reference is tractable, False otherwise.

        Criteria:
        - accessURI == ""
        - alternateURI == ""
        - bibliographicURI == "http://www.worldcat.org/oclc/32624915"
        - citationDetail == ""
        - formattedCitation == "TAVO Index (Vol. 1, p. 100)"
        - otherIdentifier in {"", " "}
        - shortTitle == ""
        - type == "cites"
        """
        return (
            self._rx_citation_detail_tractable.match(
                self._raw_ref_dict["formattedCitation"]
            )
            is not None
            and self._raw_ref_dict["shortTitle"] == ""
            and self._raw_ref_dict["type"] == "cites"
        )
