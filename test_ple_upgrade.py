import unittest
from eng_verifier_tools import to_si, from_si, verify_dual_method, check_safety_margin
from engineering_note import ENGINEER_NOTE


class TestPleHarnessUpgrade(unittest.TestCase):
    def test_unit_conversion_roundtrip_and_dimension_guard(self):
        dim, pa = to_si(100.0, "ksi")
        self.assertEqual(dim, "P")
        mpa = from_si(pa, "MPa", expected_dim="P")
        self.assertAlmostEqual(mpa, 689.4757, places=3)
        with self.assertRaises(ValueError):
            from_si(pa, "ft", expected_dim="P")

    def test_dual_method_cross_check(self):
        ok = verify_dual_method(245.1, 246.0, rel_tol=0.01)
        self.assertTrue(ok.passed)
        bad = verify_dual_method(245.1, 270.0, rel_tol=0.01)
        self.assertFalse(bad.passed)

    def test_safety_margin_gate(self):
        res = check_safety_margin(120e6, 250e6, min_fos=1.5)
        self.assertTrue(res["compliant"])
        self.assertGreater(res["fos"], 2.0)

    def test_engineer_note_has_all_5_phases(self):
        for phase in ("PHASE 1", "PHASE 2", "PHASE 3", "PHASE 4", "PHASE 5"):
            self.assertIn(phase, ENGINEER_NOTE)


if __name__ == "__main__":
    unittest.main()
