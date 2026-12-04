#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Fix TAVO Index references
"""


class TAVOIndexRef:
    """
    A class to represent a TAVO Index reference and provide methods for checking and fixing it.
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the TAVOIndexRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.
        """
        self._raw_ref_dict = ref_dict
