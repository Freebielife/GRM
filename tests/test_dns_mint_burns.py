import unittest

from scripts.burn_summary import DAY, dns_mint_summary


class DnsMintBurnsTests(unittest.TestCase):
    def test_dns_subtotal_and_additive_days_are_different(self):
        audit = {"asOf": DAY * 10, "source": "https://api.gramforge.org/", "days": [
            {"start": DAY, "units": "1000000000001", "count": 1},
            {"start": DAY * 2, "units": "2000000000000", "count": 2},
            {"start": DAY * 3, "units": "3000000000000", "count": 3},
        ]}
        contract = {"since": DAY * 4, "rows": [{"time": DAY * 2 + 100}]}
        result = dns_mint_summary(audit, contract)
        self.assertEqual(result["units"], "6000000000001")
        self.assertEqual(result["count"], 6)
        self.assertEqual(result["historicalUnits"], "1000000000001")

    def test_repeat_auction_burns_are_visible_only_in_the_collection_total(self):
        first = {"start": DAY, "units": "1000000000000", "count": 1}
        all_dns = {"start": DAY, "units": "3000000000000", "count": 2}
        audit = {"asOf": DAY * 3, "source": "https://api.gramforge.org/",
                 "days": [first], "collectionDays": [all_dns]}
        summary = dns_mint_summary(audit, {"since": DAY * 3})
        self.assertEqual(summary["units"], "1000000000000")
        self.assertEqual(summary["collectionUnits"], "3000000000000")
        self.assertEqual(summary["historicalUnits"], "3000000000000")

    def test_unknown_history_never_implies_disjoint_coverage(self):
        audit = {"asOf": DAY * 10, "source": "https://api.gramforge.org/", "days": [
            {"start": DAY, "units": "1000000000000", "count": 1},
        ]}
        self.assertEqual(dns_mint_summary(audit, {})["historicalUnits"], "0")
