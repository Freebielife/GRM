"""Deduplicate the verified burn archive and sum in integer base units."""
from decimal import Decimal


def summarize(snapshot):
    contract = snapshot.get("burns", {})
    zero = snapshot.get("zeroBurns", {})
    seen = set()
    summary = {}
    for key, section in (("contract", contract), ("zero", zero)):
        units = 0
        for row in section.get("rows", []):
            if row["tx"] not in seen:
                units += int(Decimal(row["tokenAmount"]) * 10**9)
                seen.add(row["tx"])
        summary[key] = {"units": str(units), "complete": section.get("complete") is True}
    return summary
