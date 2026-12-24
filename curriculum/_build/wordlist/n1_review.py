# curriculum/_build/wordlist/n1_review.py
# -*- coding: utf-8 -*-
"""The reviewed N1 decisions (spec §20.2). A card that names the row's sense with an exact gloss on one side only is
checked: an entry with one dictionary sense passes by rule, every other one has a decision in jlpt_n1_pins.json.

A decision is bound to the exact row, card, sense and glosses that the reviewer read. Any change stops the build:
a stale decision never counts, and it is never written again from the current data. wordlist/build.py makes the audit from
its own list and checks each decision before it accepts the list. Only `baseline` selects words; `r10` and `r11` are
proposals that wait for the operator."""
import json
from collections import defaultdict
from pathlib import Path

from wordlist.jlpt_sense import card_credit

PINS = Path(__file__).resolve().parents[1] / "jlpt_n1_pins.json"
FIELDS = ("level", "expression", "reading", "meaning", "entry", "item", "card", "sense", "sense_gloss", "card_evidence", "entry_status")
CREDITED = ("verified", "equivalent")


def load_pins():
    return {int(s): p for s, p in json.loads(PINS.read_text(encoding="utf-8")).items()}


def n1_units(audit):
    """entry -> its N1 rows; an entry that counts at an easier level is left out."""
    units = defaultdict(list)
    for u in audit:
        if u["level"] == 1 and u["entry_status"] and not u["entry_status"].startswith("counted"):
            units[u["seq"]].append(u)
    return units


def _requirements(units):
    return [{k: u[k] for k in FIELDS} for u in units]


def validate(seq, units, senses, pin):
    """Raise ValueError when the evidence differs from what the reviewer read."""
    def need(ok, what):
        if not ok:
            raise ValueError(f"{seq} {units[0]['expression'] if units else ''}: needs-review ({what})")

    if pin is None:
        need(len(senses) == 1 and all(u["sense"] == 0 and card_credit(u["meaning"], u["card"], senses)[0] == "exact one side"
                                      for u in units), "no decision, and the rule for one sense does not hold")
        return
    need(_requirements(units) == pin["requirements"], "the card, the row or its sense changed")
    need(senses == pin["glosses"], "the dictionary senses changed")
    named = pin["requirement_senses"]
    need(len(named) == len(units) and all(0 <= i < len(senses) for group in named for i in group), "a sense that does not exist")
    no_match = pin["verdict"] == "E" and named == [[]]  # ～薬: the reviewer found no sense for the row
    need(no_match or (all(named) and pin["sense"] in named[0]), "no sense named")
    if pin["verdict"] == "C":
        for u, group in zip(units, named):
            _, row, card = card_credit(u["meaning"], u["card"], senses)
            need(set(group) <= row & card, "the row and the card do not share this sense")


def recount(audit, pins, glosses):
    """glosses(seq) -> [[gloss, ...], ...]. Counts and rows for the report."""
    units = n1_units(audit)
    baseline = {s for s, us in units.items() if all(u["entry_status"] in CREDITED for u in us)}
    one_side = {s for s in baseline if any(u["card_evidence"] == "exact one side" for u in units[s])}
    excluded = {s for s, us in units.items() if any(u["entry_status"] in ("sense-not-on-card", "needs-review") for u in us)}
    rows = []
    for s in sorted(one_side | excluded | set(pins)):
        pin = pins.get(s)
        validate(s, units.get(s, []), glosses(s), pin)
        if s not in one_side | excluded:
            raise ValueError(f"{s}: this decision is not needed any more")
        first = pin["verdict"] if pin else "C"
        hold = pin.get("hold") if pin else None
        rows.append({"seq": s, "group": "exact one side" if s in one_side else "excluded", "basis": "manual" if pin else "rule",
                     "r10": first, "verdict": "P" if hold else first,
                     "why": hold or (pin["why"] if pin else "One dictionary sense, with an exact gloss on one side."),
                     "requirements": _requirements(units[s])})
    denominator = len(units) + sum(u["level"] == 1 and u["status"] in ("unmatched", "unresolved") for u in audit)
    r10, r11 = ((baseline - one_side) | {r["seq"] for r in rows if r[key] in ("C", "R")} for key in ("r10", "verdict"))
    return {"denominator": denominator, "target": -(-denominator * 8 // 10), "baseline": len(baseline), "r10": len(r10), "r11": len(r11),
            "removed": sorted(baseline - r10), "recovered": sorted(r10 - baseline), "held": sorted(r10 - r11), "rows": rows}
