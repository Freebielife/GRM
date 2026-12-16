import unittest
from scripts.offline_snapshot import fit_snapshot, plain_encode


class OfflineSnapshotTests(unittest.TestCase):
    def test_full_when_it_fits(self):
        source = {"schema": 1, "token": "token", "trades": {"rows": []}}
        view, payload = fit_snapshot(source, 1000)
        self.assertEqual(view, source)
        self.assertEqual(payload, plain_encode(source))

    def test_cut_preserves_whole_timestamp_groups_and_archive(self):
        rows = [{"time": 100 - i // 2, "wallet": str(i), "tx": str(i) * 64}
                for i in range(20)]
        source = {"trades": {"since": 1, "asOf": 100, "rows": rows},
                  "holders": {"holders": [{"wallet": "holder"}]},
                  "identity": {"asOf": 100, "byWallet": {"holder": {}, "unused": {"name": "x" * 2000}}}}
        original = plain_encode(source)
        view, payload = fit_snapshot(source, 1200)
        self.assertLessEqual(len(payload.encode()), 1200)
        self.assertEqual(plain_encode(source), original)
        self.assertEqual(view["trades"]["rows"], [r for r in rows if r["time"] >= view["trades"]["since"]])
        self.assertIn("holder", view["identity"]["byWallet"])
        self.assertNotIn("unused", view["identity"]["byWallet"])
        self.assertTrue(view["offlinePreview"])

    def test_large_burn_archive_keeps_exact_totals_after_preview_truncation(self):
        rows = [{"time": 2000 - i, "tx": f"{i:064x}", "tokenAmount": "0.000000001"}
                for i in range(1500)]
        source = {"burns": {"asOf": 2000, "since": 1, "rows": rows},
                  "zeroBurns": {"asOf": 2000, "since": 1, "rows": [rows[0]]}}
        view, payload = fit_snapshot(source, 2500)
        self.assertLessEqual(len(payload.encode()), 2500)
        self.assertLess(len(view["burns"]["rows"]), len(rows))
        self.assertEqual(len(source["burns"]["rows"]), 1500)
        self.assertGreater(view["burns"]["since"], source["burns"]["since"])
        self.assertEqual(view["burnSummary"], {
            "contract": {"units": "1500", "complete": False},
            "zero": {"units": "0", "complete": False},
        })
