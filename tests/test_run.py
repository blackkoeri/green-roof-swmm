import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run


class TestModel(unittest.TestCase):
    def test_patterns_keep_the_daily_total(self):
        for pattern in run.PATTERNS:
            lines = run.rain_lines([(dt.datetime(2024, 8, 1), 24.0)], False, pattern).splitlines()
            self.assertEqual(len(lines), 8)
            self.assertAlmostEqual(sum(float(l.split()[3]) * 3 for l in lines), 24.0, 2)

    def test_hourly_rain_from_another_year(self):
        text = run.build_cases([(dt.datetime(2030, 7, 1, 5), 12.5)], True)["bare_roofs"]
        self.assertIn("07/01/2030  05:00  12.5000", text)
        self.assertIn("INTENSITY 1:00", text)
        self.assertRegex(text, r"(?m)^START_DATE +06/01/2030")
        self.assertRegex(text, r"(?m)^END_DATE +10/01/2030")

    def test_every_roof_is_covered_and_connected(self):
        green = run.build_cases([(dt.datetime(2024, 6, 1), 0.0)])["green_roofs"]
        roofs = [l.split() for l in green.splitlines()
                 if " GR_150 " in l and len(l.split()) > 7]
        self.assertEqual(len(roofs), 26)
        self.assertTrue(all(float(r[4]) > 0 for r in roofs))
        pipes = green.split("[CONDUITS]")[1].split("[XSECTIONS]")[0]
        for n in range(1, 27):
            self.assertRegex(pipes, rf"\bj{n:03d}\b")

    @unittest.skipUnless(run.find_swmm(), "EPA SWMM is not installed")
    def test_sample_run(self):
        with tempfile.TemporaryDirectory() as d:
            rows = {r["case"]: r for r in run.run_all(
                run.find_swmm(), run.ROOT / "data" / "sample_rain.csv", "uniform", Path(d))}
        self.assertEqual(rows["bare_roofs"]["flooding_ML"], 0)
        self.assertEqual(rows["green_roofs"]["flooding_ML"], 0)


if __name__ == "__main__":
    unittest.main()
