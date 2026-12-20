"""Check the observation counts, episode coverage and selected classifier."""

import csv
import json
from collections import Counter
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ("outputs" if "--rebuilt" in sys.argv else "results")
ANNOTATIONS = ROOT / "data" / "annotations"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


class StudyChecks(unittest.TestCase):
    def test_events(self):
        events = list(read(ANNOTATIONS / "Events.csv"))
        cases = list(read(ANNOTATIONS / "Case review.csv"))
        self.assertEqual(len(events), 234)
        self.assertEqual(len(cases), 16)
        self.assertEqual({r["case"] for r in events}, {r["case"] for r in cases})
        self.assertEqual(
            Counter(r["classification"] for r in cases),
            dict(after=8, overlap=1, uncertain=5, missing=2),
        )
        for r in cases:
            if r["reaction"]:
                self.assertAlmostEqual(
                    float(r["reaction"]) - float(r["first_stop"]),
                    float(r["delta"]),
                    places=3,
                )
        decisions = list(read(ANNOTATIONS / "Decisions.csv"))
        self.assertEqual(
            Counter(r["decision"] for r in decisions), {"1": 19, "0": 29, "?": 3}
        )

    def test_predictions(self):
        results = json.loads((OUT / "results.json").read_text())
        for episode, n, count in [(11, 31970, 29130), (12, 31980, 30116)]:
            r = results[str(episode)]
            timeline = list(read(OUT / f"timeline{episode}.csv"))
            self.assertEqual([int(x["frame"]) for x in timeline], list(range(1, n + 1)))
            self.assertEqual(sum(int(x["down"]) for x in timeline), r["flags"])
            pairs = Counter(
                (x["visual"], x["down"])
                for x in read(OUT / f"labels{episode}.csv")
                if x["visual"] != "?" and x["down"] != ""
            )
            self.assertEqual(sum(pairs.values()), count)
            for key, pair in zip(["tn", "fp", "fn", "tp"], ["00", "01", "10", "11"]):
                self.assertEqual(pairs[tuple(pair)], r["tree"][key])
        if OUT.name == "outputs":
            self.assertEqual(
                results, json.loads((ROOT / "results/results.json").read_text())
            )


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
