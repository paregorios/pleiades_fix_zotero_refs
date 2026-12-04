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


class TAVOIndexRef(BaseRef):
    """
    A class to represent a TAVO Index reference and provide methods for checking and fixing it.
    """

    def __init__(self, ref_dict: dict):
        """
        Initialize the TAVOIndexRef object with a reference dictionary.

        :param ref_dict: The reference dictionary to be processed.
        """
        super().__init__(ref_dict)
