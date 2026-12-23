"""Compare two observed channels on one target roster. Run as python -m tools.mix INPUT."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from .offer import unique_object


def count(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def ratio(value):
    return None if value is None else [value.numerator, value.denominator]


def compare_mix(record):
    fields = {"version", "currency", "window", "switch_minor", "groups"}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError("Expected the documented mix-1 fields")
    if record["version"] != "mix-1" or record["currency"] != "USD":
        raise ValueError("Only mix-1 using signed USD cents is supported")
    if not isinstance(record["window"], str) or not record["window"].strip():
        raise ValueError("A comparable observation window is required")
    switch = count(record["switch_minor"], "switch_minor")
    groups = record["groups"]
    if not isinstance(groups, list) or not groups:
        raise ValueError("Provide at least one buyer group")
    names = set()
    totals = {arm: {"assigned": 0, "net": 0, "supported": 0, "target_net": Fraction()}
              for arm in ("A", "B")}
    volume = 0
    for group in groups:
        if not isinstance(group, dict) or set(group) != {"group", "target", "A", "B"}:
            raise ValueError("Each group requires its label, target count and both arms")
        name = group["group"]
        if not isinstance(name, str) or not name.strip() or name.strip().casefold() in names:
            raise ValueError("Group labels must be unique and nonempty")
        names.add(name.strip().casefold())
        target = count(group["target"], "target")
        volume += target
        for arm, total in totals.items():
            cell = group[arm]
            if not isinstance(cell, dict) or set(cell) != {"assigned","net_minor"}:
                raise ValueError("Expected assigned and net_minor for each cell")
            n = count(cell["assigned"], "assigned")
            net = cell["net_minor"]
            if type(net) is not int or (not n and net):
                raise ValueError("Net must be signed integer cents allocable to assigned buyers")
            total["assigned"] += n
            total["net"] += net
            if n:
                total["supported"] += target
                total["target_net"] += target * Fraction(net, n)
    if not volume:
        raise ValueError("The target roster must contain at least one account")

    result = {}
    for arm, total in totals.items():
        observed = Fraction(total["net"], total["assigned"]) if total["assigned"] else None
        target_net = total["target_net"] if total["supported"] == volume else None
        result[arm] = {"raw_minor_per_assigned": ratio(observed),
                       "target_accounts_supported": total["supported"],
                       "target_minor_per_assigned": ratio(target_net / volume) if target_net is not None else None,
                       "target_net_minor_before_switch": ratio(target_net)}
    gap = None
    if all(total["supported"] == volume for total in totals.values()):
        gap = totals["A"]["target_net"] - totals["B"]["target_net"] + switch
    return {"currency": "USD", "window": record["window"], "target_accounts": volume,
            "switch_minor": switch, "arms": result, "A_minus_B_after_switch_minor": ratio(gap),
            "B_change_minor_per_target_to_tie": ratio(gap / volume) if gap is not None else None}


def verify_handoff(result, proposed):
    """Check absolute arm amounts as well as the difference before reusing a forecast."""
    a = result["arms"]["A"]["target_net_minor_before_switch"]
    b = result["arms"]["B"]["target_net_minor_before_switch"]
    if a is None or b is None:
        raise ValueError("Full target support is required to verify a point forecast")
    expected = {
        "A_before_switch_minor": Fraction(*a),
        "B_before_switch_minor": Fraction(*b),
        "B_after_switch_minor": Fraction(*b) - result["switch_minor"],
        "A_minus_B_after_switch_minor": Fraction(*result["A_minus_B_after_switch_minor"]),
    }
    if not isinstance(proposed, dict) or set(proposed) != set(expected):
        raise ValueError("Provide the four documented forecast amounts")
    for name, correct in expected.items():
        value = proposed[name]
        if type(value) is int:
            amount = Fraction(value)
        elif (isinstance(value, list) and len(value) == 2 and
              all(type(x) is int for x in value) and value[1] > 0):
            amount = Fraction(*value)
        else:
            raise ValueError(f"{name} must be integer cents or an exact integer pair")
        if amount != correct:
            raise ValueError(f"{name} differs from the source calculation; hold the handoff")
    return {name: ratio(value) for name, value in expected.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--verify-handoff",type=Path,help="Check four proposed amounts in a second JSON file")
    args = parser.parse_args()
    try:
        source = json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        output = compare_mix(source)
        if args.verify_handoff is not None:
            proposal = json.loads(args.verify_handoff.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
            output["verified_handoff_minor"] = verify_handoff(output, proposal)
    except (OSError, ValueError) as error:
        parser.exit(2, str(error) + "\n")
    print(json.dumps(output, indent=2))
