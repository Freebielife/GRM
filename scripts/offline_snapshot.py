"""Fit a verified offline view into the HTML budget without touching the archive."""
import json
from scripts.burn_summary import summarize


def plain_encode(snapshot):
    return json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))


def escaped(encoder, snapshot):
    return encoder(snapshot).replace("<", r"\u003c")


def _wallets(snapshot):
    wallets = set()
    for key in ("trades", "burns", "zeroBurns", "holders", "pools"):
        section = snapshot.get(key, {})
        for row in section.get("rows", section.get("holders", [])):
            if row.get("wallet"):
                wallets.add(row["wallet"])
    for rows in snapshot.get("compactView", {}).get("sellers", {}).values():
        wallets.update(row["wallet"] for row in rows)
    return wallets


def _preview(source, count, burn_count, burn_summary):
    result = dict(source)
    section = source.get("trades", {})
    rows = section.get("rows", [])
    if count < len(rows):
        # Keep whole timestamp groups; never claim coverage of an incomplete second.
        ordered = sorted(rows, key=lambda row: row["time"], reverse=True)
        cutoff = ordered[count - 1]["time"]
        kept = [row for row in rows if row["time"] >= cutoff]
        if len(kept) < len(rows):
            result["trades"] = {**section, "rows": kept,
                                "since": max(section["since"], cutoff)}
            if "tradeHistory" in source:
                history = source["tradeHistory"]
                result["tradeHistory"] = {**history, "complete": False,
                    "byPool": {key: {**value, "complete": False,
                        "since": max(value.get("since", cutoff), cutoff)}
                        for key, value in history.get("byPool", {}).items()}}
    for key in ("burns", "zeroBurns"):
        part = source.get(key)
        if part and len(part.get("rows", [])) > burn_count:
            kept = sorted(part["rows"], key=lambda row: row["time"], reverse=True)[:burn_count]
            # Keep the boundary second out of period totals if only some of its rows fit.
            cutoff = kept[-1]["time"] + 1
            result[key] = {**part, "rows": kept,
                           "since": max(part.get("since", 1), cutoff), "complete": False}
    if burn_summary is not None:
        result["burnSummary"] = burn_summary
    wallets = _wallets(result)
    for key in ("identity", "domains", "fragmentNumbers"):
        part = result.get(key)
        if part and "byWallet" in part:
            result[key] = {**part, "byWallet": {wallet: record
                for wallet, record in part["byWallet"].items() if wallet in wallets}}
    result["offlinePreview"] = {"tradeRows": len(result.get("trades", {}).get("rows", [])),
                                "fullTradeRows": len(rows), "walletMetadataLimited": True}
    return result


def fit_snapshot(snapshot, budget, encoder=plain_encode):
    """Return (view, escaped payload); fail safely if essential data cannot fit."""
    if budget <= 0:
        raise ValueError("HTML template alone exceeds size budget")
    payload = escaped(encoder, snapshot)
    if len(payload.encode("utf-8")) <= budget:
        return snapshot, payload
    count = min(8192, len(snapshot.get("trades", {}).get("rows", [])))
    burn_count = 1024
    burn_summary = snapshot.get("burnSummary")
    if burn_summary is None and ("burns" in snapshot or "zeroBurns" in snapshot):
        burn_summary = summarize(snapshot)
    while True:
        view = _preview(snapshot, max(1, count), burn_count, burn_summary)
        payload = escaped(encoder, view)
        if len(payload.encode("utf-8")) <= budget:
            return view, payload
        if count <= 1 and burn_count <= 1:
            raise ValueError("Essential offline snapshot exceeds HTML budget; full archive retained")
        count = max(1, count // 2)
        burn_count = max(1, burn_count // 2)
