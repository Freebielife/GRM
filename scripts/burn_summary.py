"""Deduplicate the verified burn archive and sum in integer base units."""
from decimal import Decimal
import json
from pathlib import Path

from assets import MASTER

DNS_AUDIT = Path(__file__).resolve().parents[1] / "data" / "dns-mint-burns.json"
DAY = 86400


def dns_mint_summary(audit, contract):
    days = audit["days"]
    collection_days = audit.get("collectionDays", days)
    # A historical bucket is additive only when its entire UTC day precedes
    # both the archive's coverage boundary and every retained contract burn.
    bounds = [row["time"] for row in contract.get("rows", [])]
    if contract.get("since"):
        bounds.append(contract["since"])
    cutoff = min(bounds, default=0)
    return {
        "units": str(sum(int(day["units"]) for day in days)),
        "count": sum(day["count"] for day in days),
        "collectionUnits": str(sum(int(day["units"]) for day in collection_days)),
        "collectionCount": sum(day["count"] for day in collection_days),
        "historicalUnits": str(sum(int(day["units"]) for day in collection_days
                                   if day["start"] + DAY <= cutoff)),
        "asOf": audit["asOf"],
        "source": audit["source"],
        "burnSource": audit.get("burnSource", audit["source"]),
    }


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
    if snapshot.get("token") == MASTER and DNS_AUDIT.is_file():
        audit = json.loads(DNS_AUDIT.read_text(encoding="utf-8"))
        summary["dnsMint"] = dns_mint_summary(audit, contract)
    return summary
