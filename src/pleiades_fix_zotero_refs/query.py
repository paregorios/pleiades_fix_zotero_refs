#
# This file is part of pleiades-fix-zotero-refs
# by Tom Elliott for the Institute for the Study of the Ancient World
# (c) Copyright 2026 by New York University
# Licensed under the AGPL-3.0; see LICENSE.txt file.
#

"""
Query!
"""

from camel_converter import to_camel
from pprint import pformat, pprint
import re


class Query:
    """
    Define and run a query
    """

    def __init__(
        self,
        index: dict,
        access_uri: dict | None = None,
        bibliographic_uri: dict | None = None,
        formatted_citation: dict | None = None,
        short_title: dict | None = None,
    ):
        self._rx_zoturi = re.compile(
            r"https://www.zotero.org/groups/pleiades/items/[0-9A-Z]{8}"
        )

        self._index = index
        self._access_uri = access_uri
        self._bibliographic_uri = bibliographic_uri
        self._formatted_citation = formatted_citation
        self._short_title = short_title

    def run(self) -> dict:
        hits = dict()
        key_list = [
            "access_uri",
            "bibliographic_uri",
            "formatted_citation",
            "short_title",
        ]
        for k in key_list:
            hits[k] = self._match(k)
        key_list = sorted(
            [k for k in key_list if len(hits[k]) > 0], key=lambda x: len(hits[x])
        )
        id_sets = {k: set() for k in key_list}
        match_vals_by_id = dict()
        for k in key_list:
            for match_val, matched_refs in hits[k].items():
                for obj_id, ref_nums in matched_refs.items():
                    for ref_num in ref_nums:
                        composite_id = ":".join((obj_id, str(ref_num)))
                        id_sets[k].add(composite_id)
                        try:
                            match_vals_by_id[composite_id]
                        except KeyError:
                            match_vals_by_id[composite_id] = dict()
                        finally:
                            match_vals_by_id[composite_id][k] = match_val
        combined_set = set.intersection(*[s for s in id_sets.values()])
        results = {
            composite_id: match_vals_by_id[composite_id]
            for composite_id in combined_set
        }
        return results

    def _match(self, attrname: str) -> dict:
        rules = getattr(self, f"_{attrname}")
        if rules is None:
            return {}
        index = self._index[to_camel(attrname).replace("Uri", "URI")]

        results = dict()
        for rule_k in ["fullmatch", "startswith", "endswith", "zoturi", "contains"]:
            try:
                target_val = rules[rule_k]
            except KeyError:
                pass
            else:
                if rule_k == "empty":
                    results[""] = index.get("", {})
                    break

                if rule_k == "fullmatch":
                    results[target_val] = index.get(target_val, {})
                    break

                if rule_k == "startswith":
                    for k, v in {
                        k: index.get(k, {})
                        for k in index.keys()
                        if k.startswith(target_val)
                    }.items():
                        results[k] = v
                    break

                if rule_k == "endswith":
                    for k, v in {
                        k: index.get(k, {})
                        for k in index.keys()
                        if k.endswith(target_val)
                    }.items():
                        results[k] = v
                    break

                if rule_k == "contains":
                    for k, v in {
                        k: index.get(k, {}) for k in index.keys() if target_val in k
                    }.items():
                        results[k] = v
                    break

                if rule_k == "zoturi":
                    if target_val not in {"valid", "invalid"}:
                        raise ValueError(
                            f"Expected 'valid' or 'invalid' for target_value for rule 'zoturi' but got '{target_val}'"
                        )
                    for k, v in index.items():
                        m = self._rx_zoturi.fullmatch(k)
                        if target_val == "invalid" and m is None:
                            results[k] = v
                        elif target_val == "valid" and m is not None:
                            results[k] = v
        return results
