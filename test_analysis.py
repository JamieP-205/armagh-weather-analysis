import unittest
from analyze import ROOT, reading, parse, annual


class AnalysisTests(unittest.TestCase):
    def test_missing_is_not_zero(self):
        self.assertEqual(reading("---"), (None, "missing"))
        self.assertEqual(reading("0"), (0.0, ""))

    def test_flags_preserved(self):
        self.assertEqual(reading("19.9*"), (19.9, "estimated"))
        self.assertEqual(reading("108.5#"), (108.5, "kipp_zonen"))

    def test_invalid_token_fails(self):
        with self.assertRaises(ValueError):
            reading("unknown")

    def test_duplicates_fail(self):
        with self.assertRaises(ValueError):
            parse("2021 1 1 1 1 1 1\n2021 1 2 2 2 2 2")

    def test_partial_year_is_not_annual_total(self):
        result = annual(parse("2021 1 1 1 1 1 1"))[0]
        self.assertIsNone(result["rain"])
        self.assertEqual(result["rain_months"], 1)

    def test_complete_year_and_provisional(self):
        data = parse("\n".join(f"2020 {m} 10* 5 0 10 2 Provisional" for m in range(1, 13)))
        result = annual(data)[0]
        self.assertEqual(result["rain"], 120)
        self.assertEqual(result["tmax"], 10)
        self.assertEqual(result["af"], 0)
        self.assertEqual(result["provisional_months"], 12)

    def test_temperature_weighted_by_calendar_days(self):
        data = parse("\n".join(f"2020 {m} {29 if m == 2 else 0} 0 0 0 0" for m in range(1, 13)))
        self.assertAlmostEqual(annual(data)[0]["tmax"], 29 * 29 / 366)

    def test_single_missing_metric_does_not_hide_others(self):
        data = parse("\n".join(f"2020 {m} 10 5 0 10 {'---' if m == 2 else 2}" for m in range(1, 13)))
        result = annual(data)[0]
        self.assertIsNone(result["sun"])
        self.assertEqual(result["rain"], 120)

    def test_real_data_annual_temperature(self):
        records = parse((ROOT / "data/armaghdata.txt").read_text(encoding="utf-8-sig"))
        result = next(r for r in annual(records) if r["year"] == 1900)
        self.assertAlmostEqual(result["tmax"], 12.715068, places=6)

    def test_real_data_annual_rainfall(self):
        records = parse((ROOT / "data/armaghdata.txt").read_text(encoding="utf-8-sig"))
        result = next(r for r in annual(records) if r["year"] == 1853)
        self.assertEqual(len(records), 2028)
        self.assertAlmostEqual(result["rain"], 636.3, places=6)


if __name__ == "__main__":
    unittest.main()
