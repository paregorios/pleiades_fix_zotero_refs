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
import logging
from pprint import pformat, pprint
import re
from re import Pattern
import validators


class Rule:
    """
    Single-field rule for a query
    """

    rule_verbs = ["fullmatch", "startswith", "endswith", "valid", "contains"]

    def __init__(self, rule_verb: str, target_value: str | Pattern):
        if rule_verb not in self.rule_verbs:
            raise ValueError(
                f"Unsupported rule verb '{rule_verb}'. Must be one of {', '.join(self.rule_verbs)}"
            )
        if not isinstance(target_value, (str, Pattern)):
            raise TypeError(
                f"Unsupported target value type ({type(target_value)}). Must be one of str, Pattern."
            )
        self._rule_verb = rule_verb
        if rule_verb == "fullmatch":
            if not isinstance(target_value, Pattern):
                raise TypeError(f"Expected Pattern but got {type(target_value)}")
        else:
            if not isinstance(target_value, str):
                raise TypeError(f"Expected str but got {type(target_value)}")
        self._target_value = target_value

    def matches(self, candidate_value: str) -> bool:
        """
        See if the candidate value passes the rule or not
        """
        method_name = f"_matches_{self._rule_verb}"
        return getattr(self, method_name)(candidate_value)

    def _matches_fullmatch(self, candidate_value: str) -> bool:
        """
        Regular expression fullmatch
        """
        rx = self._target_value
        if not isinstance(rx, Pattern):
            raise TypeError(f"Expected Pattern but got {type(rx)}")
        return rx.fullmatch(candidate_value) is not None

    def _matches_startswith(self, candidate_value: str) -> bool:
        """
        String starts with
        """
        return candidate_value.startswith(self._target_value)  # type: ignore

    def _matches_endswith(self, candidate_value: str) -> bool:
        """
        String ends with
        """
        return candidate_value.endswith(self._target_value)  # type: ignore

    def _matches_valid(self, candidate_value: str) -> bool:
        """
        String value validates
        """
        vmethod = getattr(validators, self._target_value)  # type: ignore
        return vmethod(candidate_value)

    def _matches_contains(self, candidate_value: str) -> bool:
        """
        String value contains
        """
        return self._target_value in candidate_value  # type: ignore

    def __str__(self):
        if self._rule_verb == "fullmatch":
            return f"fullmatch '{self._target_value.pattern}'"  # type: ignore
        else:
            return f"{self._rule_verb} '{self._target_value}'"


class RuleSet:
    operators = {"AND", "OR"}

    def __init__(self):
        self._rules = []

    def append_rule(self, rule: Rule, operator: str = "AND"):
        if operator not in self.operators:
            raise ValueError(
                f"operator must be one of {', '.join(self.operators)}; got '{operator}'"
            )
        logger = logging.getLogger(f"RuleSet::append_rule")
        logger.debug(f"appending rule <{str(rule)}>")
        self._rules.append((operator, rule))
        logger.debug(f"self._rules:\n{pformat(self._rules, indent=2)}")

    def append_ruleset(self, rule_set: RuleSet, operator: str = "AND"):
        if operator not in self.operators:
            raise ValueError(
                f"operator must be one of {', '.join(self.operators)}; got '{operator}'"
            )
        logger = logging.getLogger(f"RuleSet::append_ruleset")
        logger.debug(f"appending ruleset <{str(rule_set)}>")
        self._rules.append((operator, rule_set))
        logger.debug(f"self._rules:\n{pformat(self._rules, indent=2)}")

    def matches(self, candidate_value: str) -> bool:
        result = True
        for operator, component in self._rules:
            this_result = component.matches(candidate_value)
            if operator == "AND":
                result = result and this_result
            elif operator == "OR":
                result = result or this_result
        return result

    def __str__(self):
        msg = []
        for operator, component in self._rules:
            msg.append(operator)
            if isinstance(component, Rule):
                msg.append(str(component))
            elif isinstance(component, RuleSet):
                msg.append("(")
                msg.append(str(component))
                msg.append(")")
            else:
                raise RuntimeError("fire from the heavens")
        return " ".join(msg)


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
