"""Young-learner D2 — task-complexity cap + turbulence fallback.

Covers the pure cap key (age-gated, distinct from D1's proficiency key), the
age_years evidence threading on the gate (compare=False), the pressure-form
cap, the stance lines, plan/preview threading, byte-identical-off rendering,
and the resolve seam.
"""

from __future__ import annotations

import os
import unittest
from unittest import mock

from backend.services.pedagogy.integration import resolve_assignment_system_prompt
from backend.services.pedagogy.plan import compile_prompt_plan, serialize_plan_preview
from backend.services.pedagogy.proficiency_gate import (
    UNGATED,
    ProficiencyGate,
    compute_proficiency_gate,
    serialize_proficiency_gate,
)
from backend.services.pedagogy.render.assignment_prompt import render_assignment_prompt
from backend.services.pedagogy.task_posture import (
    cap_follow_up_pressure,
    complexity_capped,
    task_posture_lines,
)

_GATED = ProficiencyGate(True, "novice", "assessment")
_AGED_ESTABLISHED = ProficiencyGate(False, "established", "assessment", age_years=10)
_ADULT_ESTABLISHED = ProficiencyGate(False, "established", "assessment")

_HIGH_PHRASE = "actively press for elaboration, comparison, and justification."
_BALANCED_PHRASE = "ask for one more detail or reason when answers stay too brief."

_FLAGS_OFF = {
    "PEDAGOGY_ENGINE_PROMOTE_BACK": "",
    "PEDAGOGY_ENGINE_COACH_CHIPS": "",
    "PEDAGOGY_ENGINE_ASR_POSTURE": "",
    "PEDAGOGY_ENGINE_SCRIPTED_TASKS": "",
    "PEDAGOGY_ENGINE_COMPLEXITY_CAP": "",
}


def _grammar_bootstrap(output_policy: dict | None = None):
    mapping = {
        "targetExpressions": ["Could I have"],
        "targetVocabulary": ["receipt"],
        "focusGrammar": ["past tense"],
        "feedbackPolicy": {"mode": "balanced"},
        "scaffoldPolicy": {"silenceToleranceMs": 2000},
    }
    if output_policy is not None:
        mapping["outputPolicy"] = output_policy
    return {
        "systemPromptPreview": "Base prompt",
        "assignment": {"title": "Restaurant", "taskType": "information_gap"},
        "mapping": mapping,
        "class": {"name": "English 3"},
        "curriculum": {
            "objectives": [{"id": "OBJ1", "canDo": {"en": "Order politely."}}],
            "pedagogy": {"evidence": {"minTurns": 4}},
        },
    }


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


class CappedPlanTestCase(unittest.TestCase):
    """compile_prompt_plan ANDs the flag with the key; routes stay D1's."""

    def test_capped_plan_keeps_d1_routes_independent(self):
        # Aged-but-established: capped by D2, NOT gated by D1 — grammar must
        # keep prompt_first (the two keys are deliberately independent).
        plan = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_AGED_ESTABLISHED, complexity_cap=True
        )
        self.assertTrue(plan.complexity_capped)
        grammar_routes = {t.feedback_route for t in plan.targets if t.kind == "grammar_rule"}
        self.assertEqual(grammar_routes, {"prompt_first"})

    def test_flag_off_or_gate_absent_is_uncapped(self):
        self.assertFalse(
            compile_prompt_plan(
                _grammar_bootstrap(), proficiency_gate=_AGED_ESTABLISHED, complexity_cap=False
            ).complexity_capped
        )
        self.assertFalse(
            compile_prompt_plan(_grammar_bootstrap(), complexity_cap=True).complexity_capped
        )
        self.assertFalse(
            compile_prompt_plan(
                _grammar_bootstrap(), proficiency_gate=_ADULT_ESTABLISHED, complexity_cap=True
            ).complexity_capped
        )

    def test_preview_task_posture_key_and_source(self):
        aged = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_AGED_ESTABLISHED, complexity_cap=True
        )
        self.assertEqual(
            serialize_plan_preview(aged)["taskPosture"],
            {"complexityCapped": True, "source": "age"},
        )
        gated = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_GATED, complexity_cap=True
        )
        self.assertEqual(serialize_plan_preview(gated)["taskPosture"]["source"], "proficiency")

    def test_preview_has_no_key_when_uncapped(self):
        plan = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_AGED_ESTABLISHED, complexity_cap=False
        )
        self.assertNotIn("taskPosture", serialize_plan_preview(plan))


class CappedRenderTestCase(unittest.TestCase):
    """Byte-identical off; posture lines + pressure-form cap when capped."""

    def test_uncapped_render_is_byte_identical(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                base = render_assignment_prompt(compile_prompt_plan(_grammar_bootstrap()), surface)
                for plan in (
                    compile_prompt_plan(
                        _grammar_bootstrap(),
                        proficiency_gate=_AGED_ESTABLISHED,
                        complexity_cap=False,
                    ),
                    compile_prompt_plan(
                        _grammar_bootstrap(),
                        proficiency_gate=_ADULT_ESTABLISHED,
                        complexity_cap=True,
                    ),
                ):
                    self.assertEqual(render_assignment_prompt(plan, surface), base)

    def test_capped_render_has_posture_lines_on_both_surfaces(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                prompt = render_assignment_prompt(
                    compile_prompt_plan(
                        _grammar_bootstrap(),
                        proficiency_gate=_AGED_ESTABLISHED,
                        complexity_cap=True,
                    ),
                    surface,
                )
                for line in task_posture_lines():
                    self.assertIn(line, prompt)

    def test_teacher_high_pressure_form_is_capped(self):
        bootstrap = _grammar_bootstrap(output_policy={"followUpPressure": "high"})
        uncapped = render_assignment_prompt(
            compile_prompt_plan(bootstrap, proficiency_gate=_ADULT_ESTABLISHED, complexity_cap=True),
            "text",
        )
        self.assertIn(_HIGH_PHRASE, uncapped)
        capped = render_assignment_prompt(
            compile_prompt_plan(bootstrap, proficiency_gate=_AGED_ESTABLISHED, complexity_cap=True),
            "text",
        )
        self.assertNotIn(_HIGH_PHRASE, capped)
        self.assertIn(_BALANCED_PHRASE, capped)


class ResolveSeamTestCase(unittest.TestCase):
    """The env flag is read only at the integration seam."""

    def test_flag_off_seam_is_byte_identical_even_with_aged_gate(self):
        with mock.patch.dict(os.environ, _FLAGS_OFF, clear=False):
            self.assertEqual(
                resolve_assignment_system_prompt(
                    _grammar_bootstrap(), surface="text", proficiency_gate=_AGED_ESTABLISHED
                ),
                resolve_assignment_system_prompt(_grammar_bootstrap(), surface="text"),
            )

    def test_flag_on_seam_threads_the_cap(self):
        flags = dict(_FLAGS_OFF, PEDAGOGY_ENGINE_COMPLEXITY_CAP="1")
        with mock.patch.dict(os.environ, flags, clear=False):
            prompt = resolve_assignment_system_prompt(
                _grammar_bootstrap(), surface="voice", proficiency_gate=_AGED_ESTABLISHED
            )
            self.assertIn("You own the task state", prompt)
            uncapped = resolve_assignment_system_prompt(
                _grammar_bootstrap(), surface="voice", proficiency_gate=_ADULT_ESTABLISHED
            )
            self.assertNotIn("You own the task state", uncapped)


if __name__ == "__main__":
    unittest.main()
