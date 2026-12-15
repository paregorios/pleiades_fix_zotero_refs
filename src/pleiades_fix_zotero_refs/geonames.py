#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Fix GeoNames references
"""

import logging
from pleiades_fix_zotero_refs.base_ref import BaseRef
import re


class GeoNamesRef(BaseRef):
    """
    A class to represent a GeoNames reference and provide methods for checking and fixing it.

    A broken GeoNames reference might look like this:

        {
            "accessURI": "https://www.geonames.org/10378389/tempio-di-nettuno.html",
            "alternateURI": "",
            "bibliographicURI": "",
            "citationDetail": "",
            "citationTypeURI": "http://purl.org/spar/cito/citesAsRelated",
            "formattedCitation": "GeoNames 10378389",
            "otherIdentifier": " ",
            "shortTitle": "",
            "type": "citesAsRelated"
        }

    A good one should look like this:

        {
            "accessURI": "http://www.geonames.org/10378389/tempio-di-nettuno.html",
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/2533/items/IIFE4W6M",
            "citationDetail": "10378389: Tempio di Nettuno",
            "citationTypeURI": "http://purl.org/spar/cito/cites",
            "formattedCitation": '<div class="csl-entry">Marc Wick, and Christophe Boutreux. <i>GeoNames</i>, 2005. https://www.geonames.org/.</div>',
            "otherIdentifier": "",
            "shortTitle": "GeoNames",
            "type": "citesAsRelated" (or could be "citesAsDataSource")
        }
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the GeoNames object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.

        Criteria for a good reference:
        - accessURI looks like "https://www.geonames.org/10378389/tempio-di-nettuno.html"
        - alternateURI == ""
        - bibliographicURI == "https://www.zotero.org/groups/2533/items/IIFE4W6M"
        - citationDetail looks like "10378389: Tempio di Nettuno"
        - formattedCitation == whatever Zotero generates from the API
        - otherIdentifier == ""
        - shortTitle == "GeoNames"
        - type in {"citesAsRelated", "citesAsDataSource"}

        """
        super().__init__(ref_dict)

        self._rxx_good = {
            "accessURI": re.compile(r"https://www\.geonames\.org/\d+/[a-z\-]+\.html"),
            "citationDetail": re.compile(r"\d+: [A-Za-z \-]+"),
        }
        self._values_good = {
            "alternateURI": "",
            "bibliographicURI": "https://www.zotero.org/groups/2533/items/IIFE4W6M",
            "formattedCitation": "",  # TBD: integrate local zotero API lookup
            "otherIdentifier": "",
            "shortTitle": "GeoNames",
            "type": ["citesAsRelated", "citesAsDataSource"],
        }

        self._rxx_tractable = {
            "accessURI": re.compile(
                r"https?://www\.geonames\.org/\d+(/[a-z\-]+\.html)?"
            ),
        }
        self._values_tractable = dict()

    def fix(self) -> GeoNamesRef:
        """
        Fix the reference if it is tractable.

        :return: A new GeoNamesRef object with the fixed reference.
        :raises RuntimeError: If the reference is not tractable or already good.
        """
        if self.good():
            raise RuntimeError("Reference is already good and does not need fixing.")
        if not self.tractable():
            raise RuntimeError("Reference is not tractable and cannot be fixed.")

        raise NotImplementedError(f"fix method for GeoNamesRef")
        # what follows here was from prototype TAVO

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
        new_ref = GeoNamesRef(fixed_ref_dict)
        if not new_ref.good():
            raise RuntimeError(
                f"Fixed reference is not good for some reason: {new_ref._raw_ref_dict}"
            )
        return new_ref

    def good(self) -> bool:
        """
        Check if the reference is good (i.e., not broken).

        :return: True if the reference is good, False otherwise.

        """
        logger = logging.getLogger("GeoNamesRef::good")

        good = True
        for key in [
            "accessURI",
            "alternateURI",
            "bibliographicURI",
            "citationDetail",
            "formattedCitation",
            "otherIdentifier",
            "shortTitle",
            "type",
        ]:
            this_rx = None
            this_value = None
            try:
                this_rx = self._rxx_good[key]
            except KeyError:
                try:
                    this_value = self._values_good[key]
                except KeyError:
                    continue
            v = self._raw_ref_dict[key]
            if this_rx is not None:
                good = good and (this_rx.fullmatch(v) is not None)
            elif isinstance(this_value, list):
                good = good and (v in this_value)
            elif isinstance(this_value, str):
                good = good and (v == this_value)
            else:
                raise TypeError(
                    f"{key} target value of type {type(this_value)}; expected set or list"
                )
            if not good:
                logger.debug(f"GeoNamesRef is not good: k={key}: v={v}")
                break
        return good

    def tractable(self) -> bool:
        """
        Check if the reference is tractable (i.e., can be fixed).

        :return: True if the reference is tractable, False otherwise.

        """
        tractable = True
        for key in [
            "accessURI",
            "alternateURI",
            "bibliographicURI",
            "citationDetail",
            "formattedCitation",
            "otherIdentifier",
            "shortTitle",
            "type",
        ]:
            this_rx = None
            this_value = None
            try:
                this_rx = self._rxx_tractable[key]
            except KeyError:
                try:
                    this_value = self._values_tractable[key]
                except KeyError:
                    continue
            v = self._raw_ref_dict[key]
            if this_rx is not None:
                tractable = tractable and (this_rx.fullmatch(v) is not None)
            elif isinstance(this_value, list):
                tractable = tractable and (v in this_value)
            elif isinstance(this_value, str):
                tractable = tractable and (v == this_value)
            else:
                raise TypeError(
                    f"{key} target value of type {type(this_value)}; expected set or list"
                )
            if not tractable:
                break

        return tractable
