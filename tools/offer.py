"""Summarize a single-currency, one-off earned-and-paid offer cohort. Reads one JSON file."""
import argparse
import json
from pathlib import Path

COUNTS = {"assigned", "paid"}
MONEY = {"earned_minor", "refunded_minor", "delivery_minor", "acquisition_minor",
         "other_incremental_minor", "additional_refundable_minor"}


def summarize(arm):
    if not isinstance(arm, dict) or set(arm) != COUNTS | MONEY:
        raise ValueError("Expected exactly the documented arm fields")
    for name, value in arm.items():
        if name == "additional_refundable_minor" and value is None:
            continue
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")
    if (arm["paid"] > arm["assigned"] or arm["earned_minor"] < arm["paid"]
            or (arm["paid"] == 0 and arm["earned_minor"] > 0)):
        raise ValueError("Counts and paid earned amount are inconsistent")
    net_sales = arm["earned_minor"] - arm["refunded_minor"]
    exposure = arm["additional_refundable_minor"]
    if net_sales < 0 or (exposure is not None and exposure > net_sales):
        raise ValueError("Actual or additional refunds exceed the remaining sales basis")
    contribution = (net_sales - arm["delivery_minor"] - arm["acquisition_minor"]
                    - arm["other_incremental_minor"])
    adverse = None if exposure is None else contribution - exposure
    assigned = arm["assigned"]

    def per_assigned(numerator):
        return None if not assigned or numerator is None else [numerator, assigned]

    return {"assigned": assigned, "paid": arm["paid"], "paid_conversion": per_assigned(arm["paid"]),
            "contribution_minor": contribution, "adverse_minor": adverse,
            "per_assigned_minor": per_assigned(contribution),
            "adverse_per_assigned_minor": per_assigned(adverse)}


def unique_object(entries):
    obj = {}
    for key, value in entries:
        if key in obj:
            raise ValueError("Duplicate JSON key")
        obj[key] = value
    return obj


def compare(record):
    fields = {"version", "case_id", "currency", "minor_per_unit", "window", "arms"}
    if not isinstance(record, dict) or set(record) != fields or record["version"] != "offer-1":
        raise ValueError("Expected the offer-1 envelope")
    if not all(isinstance(record[k], str) and record[k].strip() for k in ("window", "case_id")):
        raise ValueError("A case and observation window are required")
    if record["currency"] != "USD" or type(record["minor_per_unit"]) is not int or record["minor_per_unit"] != 100:
        raise ValueError("Only USD cents are supported")
    arms = record["arms"]
    if not isinstance(arms, dict) or set(arms) != {"A", "B"}:
        raise ValueError("Provide exactly arms A and B")
    return {**record, "arms": {key: summarize(arm) for key, arm in arms.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique_object))
    except (OSError, ValueError) as error:
        parser.exit(2, str(error) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
