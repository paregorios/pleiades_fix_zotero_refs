#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Base class for reference classes
"""

REF_KEYS = {
    "accessURI",
    "alternateURI",
    "bibliographicURI",
    "citationDetail",
    "citationTypeURI",
    "formattedCitation",
    "otherIdentifier",
    "shortTitle",
    "type",
}


class BaseRef:
    """
    A base class for reference classes that provides common functionality.
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the BaseRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.
        """
        if not isinstance(ref_dict, dict):
            raise TypeError("ref_dict must be a dictionary")
        if not set(ref_dict.keys()).issubset(REF_KEYS):
            raise ValueError(
                f"ref_dict contains invalid keys: {set(ref_dict.keys()) - REF_KEYS}"
            )
        self._raw_ref_dict = ref_dict

    def as_dict(self) -> dict:
        """
        Return the reference as a dictionary.

        :return: The reference dictionary.
        """
        return self._raw_ref_dict
