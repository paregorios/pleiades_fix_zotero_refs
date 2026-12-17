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
from pprint import pformat
from pleiades_fix_zotero_refs.query import (
    Query,
    QueryRS,
    Rule,
    RuleSet,
    CompoundQueryRS,
)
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

    def test_rule_serialization(self):
        r = Rule("contains", "bullfrog")
        assert str(r) == "contains 'bullfrog'"

    def test_rule_matches_rx_fullmatch_uri(self):
        r = Rule(
            "fullmatch",
            re.compile(r"https://www.zotero.org/groups/(2533|pleiades)/items/BA93AHVQ"),
        )
        assert r._matches_fullmatch(
            "https://www.zotero.org/groups/pleiades/items/BA93AHVQ"
        )


class TestRuleSet:
    def test_rule_set_a(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("contains", "bullfrog")
        rs = RuleSet()
        rs.append_rule(r1, "AND")
        rs.append_rule(r2, "AND")
        assert str(rs) == "AND startswith 'Jeremiah' AND contains 'bullfrog'"

    def test_rule_set_b(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("startswith", "Nehemiah")
        rs_a = RuleSet()
        rs_a.append_rule(r1, "AND")
        rs_a.append_rule(r2, "OR")
        assert str(rs_a) == "AND startswith 'Jeremiah' OR startswith 'Nehemiah'"

    def test_rule_set_c(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("startswith", "Nehemiah")
        rs_a = RuleSet()
        rs_a.append_rule(r1, "AND")
        rs_a.append_rule(r2, "OR")
        assert str(rs_a) == "AND startswith 'Jeremiah' OR startswith 'Nehemiah'"
        rs_b = RuleSet()
        rs_b.append_ruleset(rs_a)
        assert str(rs_b) == "AND ( AND startswith 'Jeremiah' OR startswith 'Nehemiah' )"

    def test_rule_set_d(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("startswith", "Nehemiah")
        rs_a = RuleSet()
        rs_a.append_rule(r1, "AND")
        rs_a.append_rule(r2, "OR")
        assert str(rs_a) == "AND startswith 'Jeremiah' OR startswith 'Nehemiah'"
        rs_b = RuleSet()
        rs_b.append_ruleset(rs_a)
        r3 = Rule("contains", "bullfrog")
        rs_b.append_rule(r3)
        assert (
            str(rs_b)
            == "AND ( AND startswith 'Jeremiah' OR startswith 'Nehemiah' ) AND contains 'bullfrog'"
        )

    def test_rule_set_match_a(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("contains", "bullfrog")
        rs = RuleSet()
        rs.append_rule(r1, "AND")
        rs.append_rule(r2, "AND")
        assert rs.matches("Jeremiah was a bullfrog.")

    def test_rule_set_match_d(self):
        r1 = Rule("startswith", "Jeremiah")
        r2 = Rule("startswith", "Nehemiah")
        rs_a = RuleSet()
        rs_a.append_rule(r1, "AND")
        rs_a.append_rule(r2, "OR")
        rs_b = RuleSet()
        rs_b.append_ruleset(rs_a)
        r3 = Rule("contains", "bullfrog")
        rs_b.append_rule(r3)
        assert rs_b.matches("Jeremiah was a bullfrog.")
        assert rs_b.matches("Nehemiah was a bullfrog.")
        assert not rs_b.matches("Nehemiah was an LLM.")

    def test_rule_set_match_not(self):
        r1 = Rule("startswith", "Jeremiah")
        rs = RuleSet()
        rs.append_rule(r1, "NOT")
        assert not rs.matches("Jeremiah was a bullfrog.")
        assert rs.matches("Nehemiah was a bullfrog.")


class TestQueryRS:
    @classmethod
    def setup_class(cls):
        logging.getLogger("normalize_space").setLevel(logging.ERROR)
        index_path = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
        with open(index_path, "r", encoding="utf-8") as f:
            cls.index = json.load(f)

    def test_query_rs_run_osm(self):
        rule_sets = {}

        # access_uri must point to something on open street map
        r1 = Rule("valid", "url")
        r2 = Rule("contains", "www.openstreetmap.org")
        rs = RuleSet()
        rs.append_rule(r1, "AND")
        rs.append_rule(r2, "AND")
        rule_sets["access_uri"] = rs

        # bibliographic_uri must not be the proper Pleiades Zotero URI for OpenStreetMap
        r1 = Rule(
            "fullmatch",
            re.compile(r"https://www.zotero.org/groups/pleiades/items/BA93AHVQ"),
        )
        rs = RuleSet()
        rs.append_rule(r1, "NOT")
        rule_sets["bibliographic_uri"] = rs

        qrs = QueryRS(rule_sets=rule_sets, index=self.index)
        hits = qrs.run()
        logger = logging.getLogger("test_query_rs_run")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        assert isinstance(hits, dict)

    def test_query_rs_run_ptolbibs(self):
        rule_sets = {}

        # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
        zotids = [
            "2AUSPQIZ",
            "56UMLU8H",
            "8KUG83QQ",
            "CIMP3SHE",
            "FEKS67M3",
        ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
        zot_rules = [
            Rule(
                "fullmatch",
                re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
            )
            for zotid in zotids
        ]
        rs = RuleSet()
        for zr in zot_rules:
            rs.append_rule(zr, "NOT")
        rule_sets["bibliographic_uri"] = rs

        qrs = QueryRS(rule_sets=rule_sets, index=self.index)
        hits = qrs.run()
        logger = logging.getLogger("test_query_rs_run_ptolbibs")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        logger.debug(len(hits))
        assert isinstance(hits, dict)

    def test_query_rs_run_ptol_bibs_and_short_title(self):
        rule_sets = {}

        # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
        zotids = [
            "2AUSPQIZ",
            "56UMLU8H",
            "8KUG83QQ",
            "CIMP3SHE",
            "FEKS67M3",
        ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
        zot_rules = [
            Rule(
                "fullmatch",
                re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
            )
            for zotid in zotids
        ]
        rs = RuleSet()
        for zr in zot_rules:
            rs.append_rule(zr, "NOT")
        rule_sets["bibliographic_uri"] = rs

        # short_title must start with "Ptol. "
        r = Rule("fullmatch", re.compile(r"Ptol\.? .+"))
        rs = RuleSet()
        rs.append_rule(r, "AND")
        rule_sets["short_title"] = rs

        qrs = QueryRS(rule_sets=rule_sets, index=self.index)
        hits = qrs.run()
        logger = logging.getLogger("test_query_rs_run_ptol_bibs_and_short_title")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        logger.debug(len(hits))
        assert isinstance(hits, dict)

    def test_query_rs_run_ptol_bibs_and_formatted_citation(self):
        rule_sets = {}

        # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
        zotids = [
            "2AUSPQIZ",
            "56UMLU8H",
            "8KUG83QQ",
            "CIMP3SHE",
            "FEKS67M3",
        ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
        zot_rules = [
            Rule(
                "fullmatch",
                re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
            )
            for zotid in zotids
        ]
        rs = RuleSet()
        for zr in zot_rules:
            rs.append_rule(zr, "NOT")
        rule_sets["bibliographic_uri"] = rs

        # formatted_citation must start with "Ptol. "
        r = Rule("fullmatch", re.compile(r"Ptol\.? .+"))
        rs = RuleSet()
        rs.append_rule(r, "AND")
        rule_sets["formatted_citation"] = rs

        qrs = QueryRS(rule_sets=rule_sets, index=self.index)
        hits = qrs.run()
        logger = logging.getLogger("test_query_rs_run_ptol_bibs_and_formatted_citation")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        logger.debug(len(hits))
        assert isinstance(hits, dict)

    def test_query_rs_run_ptol_bibs_and_citation_detail(self):

        rule_sets = {}

        # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
        zotids = [
            "2AUSPQIZ",
            "56UMLU8H",
            "8KUG83QQ",
            "CIMP3SHE",
            "FEKS67M3",
        ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
        zot_rules = [
            Rule(
                "fullmatch",
                re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
            )
            for zotid in zotids
        ]
        rs = RuleSet()
        for zr in zot_rules:
            rs.append_rule(zr, "NOT")
        rule_sets["bibliographic_uri"] = rs

        # citation_detail must start with "Ptol. "
        r = Rule("fullmatch", re.compile(r"Ptol\.? .+"))
        rs = RuleSet()
        rs.append_rule(r, "AND")
        rule_sets["citation_detail"] = rs

        qrs = QueryRS(rule_sets=rule_sets, index=self.index)
        hits = qrs.run()
        logger = logging.getLogger("test_query_rs_run_ptol_bibs_and_citation_detail")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        logger.debug(len(hits))
        assert isinstance(hits, dict)


class TestCompoundQueryRS:
    @classmethod
    def setup_class(cls):
        logging.getLogger("normalize_space").setLevel(logging.ERROR)
        index_path = user_cache_path("pleiades_fix_zotero_refs") / "indexes.json"
        with open(index_path, "r", encoding="utf-8") as f:
            cls.index = json.load(f)

    def test_query_rs_run_ptol(self):

        # bibliographic_uri must not be any of the proper Pleiades Zotero URIs for Ptolemy editions
        zotids = [
            "2AUSPQIZ",
            "56UMLU8H",
            "8KUG83QQ",
            "CIMP3SHE",
            "FEKS67M3",
        ]  # Müller,Nobbe,Renou,Humbach and Ziegler, Stückelberger
        zot_rules = [
            Rule(
                "fullmatch",
                re.compile(f"https://www.zotero.org/groups/pleiades/items/{zotid}"),
            )
            for zotid in zotids
        ]
        rs_zoturis = RuleSet()
        for zr in zot_rules:
            rs_zoturis.append_rule(zr, "NOT")
        rule_sets = {}
        rule_sets["bibliographic_uri"] = rs_zoturis

        # short_title or formatted_citation must start with "Ptol "
        r1 = Rule("fullmatch", re.compile(r"Ptol\.?"))
        r2 = Rule("fullmatch", re.compile(r"Ptol\.? .+"))
        rs = RuleSet()
        rs.append_rule(r1, "AND")
        rs.append_rule(r2, "OR")
        rule_sets["short_title"] = rs
        qrs_a = QueryRS(rule_sets=rule_sets, index=self.index)

        rule_sets = {}
        rule_sets["bibliographic_uri"] = rs_zoturis
        rule_sets["formatted_citation"] = rs
        qrs_b = QueryRS(rule_sets=rule_sets, index=self.index)

        rule_sets = {}
        rule_sets["bibliographic_uri"] = rs_zoturis
        rule_sets["citation_detail"] = rs
        qrs_c = QueryRS(rule_sets=rule_sets, index=self.index)

        cqrs = CompoundQueryRS()
        cqrs.append_query_rs(qrs_a, "AND")
        cqrs.append_query_rs(qrs_b, "OR")
        cqrs.append_query_rs(qrs_c, "OR")

        hits = cqrs.run()
        logger = logging.getLogger("test_query_rs_run_ptol")
        logger.debug(f"hits:\n{pformat(hits, indent=2)}")
        logger.debug(f"total hits: {len(hits)}")
        citation_detail_count = len(
            [v for v in hits.values() if "citation_detail" in v]
        )
        logger.debug(f"citation_detail_count: {citation_detail_count}")
        formatted_citation_count = len(
            [v for v in hits.values() if "formatted_citation" in v]
        )
        logger.debug(f"formatted_citation_count: {formatted_citation_count}")
        short_title_count = len([v for v in hits.values() if "short_title" in v])
        logger.debug(f"short_title_count: {short_title_count}")
        raise RuntimeError("Debugging hits")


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
