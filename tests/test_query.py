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
from pleiades_fix_zotero_refs.query import Query, Rule
from platformdirs import user_cache_path
import re
from validators import url as valid_url


class TestRule:
    def test_rule_matches_fullmatch(self):
        r = Rule("fullmatch", re.compile("Jeremiah was .+"))
        assert r._matches_fullmatch("Jeremiah was a bullfrog.")

    def test_rule_matches_fullmatch_false(self):
        r = Rule("fullmatch", re.compile("Jeremiah was .+"))
        assert not r._matches_fullmatch("Nehemiah was an LLM.")

    def test_rule_matches_startswith(self):
        r = Rule("startswith", "Jeremiah")
        assert r._matches_startswith("Jeremiah was a bullfrog.")

    def test_rule_matches_startswith_false(self):
        r = Rule("startswith", "Jeremiah")
        assert not r._matches_startswith("Nehemiah was an LLM.")

    def test_rule_matches_endswith(self):
        r = Rule("endswith", "a bullfrog.")
        assert r._matches_endswith("Jeremiah was a bullfrog.")

    def test_rule_matches_endswith_false(self):
        r = Rule("endswith", "a bullfrog.")
        assert not r._matches_endswith("Nehemiah was an LLM.")

    def test_rule_matches_valid_url(self):
        r = Rule("valid", "url")
        assert r._matches_valid("https://pleiades.stoa.org/")

    def test_rule_matches_valid_url_false(self):
        r = Rule("valid", "url")
        assert not r._matches_valid("Nehemiah was an LLM.")

    def test_rule_matches_contains(self):
        r = Rule("contains", " was ")
        assert r._matches_contains("Jeremiah was a bullfrog.")

    def test_rule_matches_contains_false(self):
        r = Rule("contains", " iced tea ")
        assert not r._matches_contains("Nehemiah was an LLM.")


class TestQuery:
    @classmethod
    def setup_class(cls):
        logging.getLogger("normalize_space").setLevel(logging.ERROR)
        index_path = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
        with open(index_path, "r", encoding="utf-8") as f:
            cls.index = json.load(f)

    def test_query_init(self):
        q = Query(index=self.index, short_title={"startswith": "Ptol. "})
        results = q.run()
        assert len(results) == 332
        for match_detail in results.values():
            assert match_detail["short_title"].startswith("Ptol. ")

    def test_query_2(self):
        q = Query(
            index=self.index,
            formatted_citation={"startswith": "Ptol."},
            bibliographic_uri={"zoturi": "invalid"},
        )
        results = q.run()
        assert len(results) <= 1264
        rx_zoturi = re.compile(
            r"https://www.zotero.org/groups/pleiades/items/[0-9A-Z]{8}"
        )
        for match_detail in results.values():
            assert match_detail["formatted_citation"].startswith("Ptol.")
            assert (
                not valid_url(match_detail["bibliographic_uri"])
                or rx_zoturi.fullmatch(match_detail["bibliographic_uri"]) is None
            )
