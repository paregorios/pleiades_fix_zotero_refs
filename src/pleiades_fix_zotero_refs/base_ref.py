#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Base class for reference classes
"""

from camel_converter import to_snake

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
        self._rxx_good = {}
        self._values_good = {}
        self._rxx_tractable = {}
        self._values_tractable = {}
        self._values_default = {
            "alternateURI": "",
            "otherIdentifier": "",
        }

    def as_dict(self) -> dict:
        """
        Return the reference as a dictionary.

        :return: The reference dictionary.
        """
        return self._raw_ref_dict

    def fix(self) -> dict:
        """
        Attempt to fix the reference if it is broken.

        :return: The fixed reference dictionary.
        """
        if self.good():
            raise RuntimeError("Reference is already good")
        if not self.tractable():
            raise RuntimeError("Reference is not tractable")

        fixed_ref = {}
        for k, v in self._raw_ref_dict.items():
            snake_k = to_snake(k).replace("_u_r_i", "_uri")
            cmd = f"_fix_{snake_k}"
            if hasattr(self, cmd):
                result = getattr(self, cmd)(v)
            elif k in self._rxx_tractable.keys():
                raise NotImplementedError(
                    f"No fix method ({cmd}) implemented for tractable key: {k}"
                )
            else:
                result = self._fix_default(k, v)
            fixed_ref[k] = result
        return fixed_ref

    def _fix_default(self, key: str, value: str) -> str:
        try:
            return self._values_default[key]
        except KeyError:
            return value

    def _fix_alternate_uri(self, value) -> str:
        return ""

    def good(self) -> bool:
        """
        Check if the reference is good (i.e., not broken).

        :return: True if the reference is good, False otherwise.
        """

        for key, pattern in self._rxx_good.items():
            if pattern.fullmatch(self._raw_ref_dict[key]) is None:
                return False
        for key, value in self._values_good.items():
            if self._raw_ref_dict.get(key) != value:
                return False
        return True

    def tractable(self) -> bool:
        """
        Check if the reference is tractable (i.e., can be processed).

        :return: True if the reference is tractable, False otherwise.
        """
        for key, pattern in self._rxx_tractable.items():
            if pattern.fullmatch(self._raw_ref_dict[key]) is None:
                return False
        for key, value in self._values_tractable.items():
            if self._raw_ref_dict[key] != value:
                return False
        return True
