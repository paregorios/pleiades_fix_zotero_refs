#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Test Querying
"""

import json
import logging
from pleiades_fix_zotero_refs.prefixes import top_prefixes


class TestPrefixes:

    def test_count1(self):
        data = [
            "ItAnt 64.4",
            "ItAnt 339.2",
            "ItAnt 47.3-5",
            "ItAnt 23.4",
            "ItAnt 114.5",
            "ItAnt 366-67",
            "ItAnt 95.5",
            "ItAnt 376-77",
            "ItAnt 80.3",
            "ItAnt 41.3-6",
            "ItAnt 379.7",
            "ItAnt 58.5-59.3",
            "ItAnt 77.4-78.3",
            "ItAnt 294.1",
            "ItAnt 41.1",
            "ItAnt 34.3-4",
            "ItAnt 2.2",
            "ItAnt 46.2-47.2",
            "ItAnt 367.3",
            "ItAnt 48.5, 50.1",
            "ItAnt 458.7",
        ]
        top = top_prefixes(data, 17)
        assert top == [("ItAnt", 21)]

    def test_count2(self):
        data = [
            "ItAnt 64.4",
            "ItAnt 339.2",
            "ItAnt 47.3-5",
            "ItAnt 48.5, 50.1",
            "RE Chicken",
            "RE Fish (G. Horst)",
            "RE Κυδωνία",
            "Str. (Meineke: Perseus) 10.4.7",
            "Str. 10.4.7",
            "Hallager 1997",
            "RE Apollonia 27",
            "Hoddinott 1975 33-41",
            "Velkov 1977 117",
            "Zahrnt 1971, 158",
            "Papazoglou 1988 399-400",
            "RGermAlt 3",
        ]
        top = top_prefixes(data, len(data))
        assert top == [
            ("ItAnt", 4),
            ("RE", 3),
            ("Str.", 1),
            ("Hallager 1997", 1),
            ("Hoddinott 1975", 1),
            ("Velkov 1977", 1),
            ("Zahrnt 1971", 1),
            ("Papazoglou 1988", 1),
            ("RGermAlt", 1),
        ]
