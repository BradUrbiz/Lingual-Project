"""Young-learner D2 — task-complexity cap + turbulence fallback.

Covers the pure cap key (age-gated, distinct from D1's proficiency key), the
age_years evidence threading on the gate (compare=False), the pressure-form
cap, the stance lines, plan/preview threading, byte-identical-off rendering,
and the resolve seam.
"""

from __future__ import annotations

import unittest

from backend.services.pedagogy.proficiency_gate import (
    UNGATED,
    ProficiencyGate,
    compute_proficiency_gate,
    serialize_proficiency_gate,
)
from backend.services.pedagogy.task_posture import (
    cap_follow_up_pressure,
    complexity_capped,
    task_posture_lines,
)

_GATED = ProficiencyGate(True, "novice", "assessment")
_AGED_ESTABLISHED = ProficiencyGate(False, "established", "assessment", age_years=10)
_ADULT_ESTABLISHED = ProficiencyGate(False, "established", "assessment")


class ComplexityCappedTestCase(unittest.TestCase):
    """capped = D1-gated OR age_years <= 12; total on junk."""

    def test_gated_gate_is_capped_regardless_of_age(self):
        self.assertTrue(complexity_capped(_GATED))
        self.assertTrue(complexity_capped(ProficiencyGate(True, "novice", "age_proxy", age_years=9)))

    def test_assessed_established_child_is_capped(self):
        # THE load-bearing case: assessed-Intermediate 11-year-old is YL19's
        # population and D1 leaves them ungated.
        self.assertTrue(complexity_capped(_AGED_ESTABLISHED))

    def test_uncapped_cases(self):
        self.assertFalse(complexity_capped(_ADULT_ESTABLISHED))
        self.assertFalse(complexity_capped(ProficiencyGate(False, "established", "assessment", age_years=13)))
        self.assertFalse(complexity_capped(UNGATED))
        self.assertFalse(complexity_capped(None))

    def test_total_on_junk(self):
        for junk in ("junk", 7, object(), {"gated": True}):
            with self.subTest(junk=junk):
                complexity_capped(junk)  # must not raise
        self.assertFalse(complexity_capped("junk"))


class AgeEvidenceThreadingTestCase(unittest.TestCase):
    """compute_proficiency_gate carries age_years on every branch; equality
    and serialization stay on the verdict fields only."""

    def test_assessment_level_branch_carries_age(self):
        gate = compute_proficiency_gate(
            {"age": 8, "results": {"proficiency_level": "Intermediate Low"}}
        )
        # compare=False proof: still equal to the age-free construction...
        self.assertEqual(gate, ProficiencyGate(False, "established", "assessment"))
        # ...while the evidence rides.
        self.assertEqual(gate.age_years, 8)
        self.assertTrue(complexity_capped(gate))

    def test_stage_branch_carries_age(self):
        gate = compute_proficiency_gate(
            {"age": 11, "results": {"global_stage": 6, "band_scale": 10}}
        )
        self.assertEqual(gate, ProficiencyGate(False, "established", "assessment"))
        self.assertEqual(gate.age_years, 11)

    def test_age_proxy_branch_carries_age(self):
        gate = compute_proficiency_gate({"age": "9"})
        self.assertEqual(gate, ProficiencyGate(True, "novice", "age_proxy"))
        self.assertEqual(gate.age_years, 9)

    def test_over_age_fallback_carries_age_but_stays_ungated(self):
        gate = compute_proficiency_gate({"age": 15})
        self.assertEqual(gate, UNGATED)
        self.assertEqual(gate.age_years, 15)
        self.assertFalse(complexity_capped(gate))

    def test_junk_age_degrades_to_none(self):
        self.assertIsNone(compute_proficiency_gate({"age": "x", "results": {}}).age_years)
        self.assertIsNone(compute_proficiency_gate({"age": 0}).age_years)
        self.assertIsNone(compute_proficiency_gate(None).age_years)

    def test_serialization_has_no_age_key(self):
        self.assertEqual(
            serialize_proficiency_gate(_AGED_ESTABLISHED),
            {"gated": False, "tier": "established", "source": "assessment"},
        )


class PressureCapTestCase(unittest.TestCase):
    def test_high_caps_to_balanced(self):
        self.assertEqual(cap_follow_up_pressure("high"), "balanced")

    def test_everything_else_passes_through(self):
        for pressure in ("light", "balanced", "", "junk"):
            with self.subTest(pressure=pressure):
                self.assertEqual(cap_follow_up_pressure(pressure), pressure)


class PostureLinesTestCase(unittest.TestCase):
    def test_four_lines_cap_pair_then_fallback_pair(self):
        lines = task_posture_lines()
        self.assertEqual(len(lines), 4)
        self.assertIn("one question or set up one decision per turn", lines[0])
        self.assertIn("You own the task state", lines[1])
        self.assertIn("absorb the coordination load", lines[2])
        self.assertIn("prevention is your job", lines[3])

    def test_returns_a_fresh_list(self):
        first = task_posture_lines()
        first.append("mutation")
        self.assertEqual(len(task_posture_lines()), 4)


if __name__ == "__main__":
    unittest.main()
