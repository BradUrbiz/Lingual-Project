"""Young-learner D1 — proficiency-gated feedback direction.

Covers the pure gate (assessment / age-proxy / total-function degradation), the
route flip in the plan compiler, the gated stance line, byte-identical-off
rendering, and the gated + fail-open reader.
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
from backend.services.pedagogy.routing import repair_directive_lines
from backend.services.practice_analytics import compute_student_proficiency_gate

_GATED = ProficiencyGate(gated=True, tier="novice", source="assessment")
_UNGATED_ASSESSED = ProficiencyGate(gated=False, tier="established", source="assessment")

_FLAGS_OFF = {
    "PEDAGOGY_ENGINE_PROMOTE_BACK": "",
    "PEDAGOGY_ENGINE_COACH_CHIPS": "",
    "PEDAGOGY_ENGINE_PROFICIENCY_GATE": "",
}


def _grammar_bootstrap():
    return {
        "systemPromptPreview": "Base prompt",
        "assignment": {"title": "Restaurant", "taskType": "information_gap"},
        "mapping": {
            "targetExpressions": ["Could I have"],
            "targetVocabulary": ["receipt"],
            "focusGrammar": ["past tense"],
            "feedbackPolicy": {"mode": "balanced"},
            "scaffoldPolicy": {"silenceToleranceMs": 2000},
        },
        "class": {"name": "English 3"},
        "curriculum": {
            "objectives": [{"id": "OBJ1", "canDo": {"en": "Order politely."}}],
            "pedagogy": {"evidence": {"minTurns": 4}},
        },
    }


class ComputeGateTestCase(unittest.TestCase):
    """compute_proficiency_gate is total and follows level > stage > age precedence."""

    def test_novice_level_string_gates(self):
        gate = compute_proficiency_gate({"results": {"proficiency_level": "Novice High"}})
        self.assertEqual(gate, ProficiencyGate(True, "novice", "assessment"))

    def test_established_level_string_does_not_gate(self):
        gate = compute_proficiency_gate({"results": {"actfl_level": "Intermediate Mid"}})
        self.assertEqual(gate, ProficiencyGate(False, "established", "assessment"))

    def test_stage_on_10_scale(self):
        base = {"results": {"global_stage": 2, "band_scale": 10}}
        self.assertTrue(compute_proficiency_gate(base).gated)
        base["results"]["global_stage"] = 3
        self.assertFalse(compute_proficiency_gate(base).gated)

    def test_stage_on_legacy_5_scale(self):
        base = {"results": {"global_stage": 1, "band_scale": 5}}
        self.assertTrue(compute_proficiency_gate(base).gated)
        base["results"]["global_stage"] = 2
        self.assertFalse(compute_proficiency_gate(base).gated)

    def test_scale_inference_without_band_scale(self):
        # Max domain band <=5 and stage <=5 -> legacy 5-scale (novice ceiling 1).
        five = {"results": {"global_stage": 2, "domain_bands": {"speaking": 3}}}
        self.assertFalse(compute_proficiency_gate(five).gated)
        five["results"]["global_stage"] = 1
        self.assertTrue(compute_proficiency_gate(five).gated)
        # A domain band above 5 -> 10-scale (novice ceiling 2).
        ten = {"results": {"global_stage": 2, "domain_bands": {"speaking": 8}}}
        self.assertTrue(compute_proficiency_gate(ten).gated)

    def test_age_proxy_when_no_results(self):
        self.assertEqual(
            compute_proficiency_gate({"age": 10}),
            ProficiencyGate(True, "novice", "age_proxy"),
        )
        self.assertTrue(compute_proficiency_gate({"age": "9"}).gated)
        self.assertEqual(compute_proficiency_gate({"age": 13}), UNGATED)
        self.assertEqual(compute_proficiency_gate({"age": 0}), UNGATED)

    def test_assessment_beats_age_proxy(self):
        gate = compute_proficiency_gate(
            {"age": 8, "results": {"proficiency_level": "Intermediate Low"}}
        )
        self.assertEqual(gate, ProficiencyGate(False, "established", "assessment"))

    def test_total_on_malformed_input(self):
        for junk in (None, "junk", 7, {"results": "junk", "age": "x"}, {"results": {}}):
            with self.subTest(junk=junk):
                self.assertEqual(compute_proficiency_gate(junk), UNGATED)

    def test_serialize(self):
        self.assertEqual(
            serialize_proficiency_gate(_GATED),
            {"gated": True, "tier": "novice", "source": "assessment"},
        )


class GatedRoutingTestCase(unittest.TestCase):
    """repair_directive_lines collapses to one recast-and-model line when gated."""

    @staticmethod
    def _lines(*, proficiency_gated: bool = False) -> list[str]:
        return repair_directive_lines(
            has_grammar_target=True,
            feedback_mode="balanced",
            recast_default=True,
            elicitation_repeat_threshold=3,
            proficiency_gated=proficiency_gated,
        )

    def test_gated_single_line_models_instead_of_prompting(self):
        lines = self._lines(proficiency_gated=True)
        self.assertEqual(len(lines), 1)
        self.assertIn("model the correct form", lines[0])
        self.assertIn("3+", lines[0])
        self.assertNotIn("self-correct on the first slip", lines[0])

    def test_ungated_grammar_lines_unchanged(self):
        self.assertEqual(self._lines(), self._lines(proficiency_gated=False))
        self.assertEqual(len(self._lines()), 2)


class GatedPlanTestCase(unittest.TestCase):
    """The compiler floors every route to recast_first and surfaces it in the preview."""

    def test_gated_plan_floors_all_routes(self):
        plan = compile_prompt_plan(_grammar_bootstrap(), proficiency_gate=_GATED)
        self.assertTrue(plan.targets)
        self.assertTrue(all(t.feedback_route == "recast_first" for t in plan.targets))
        posture = serialize_plan_preview(plan)["correctionPosture"]
        self.assertIs(posture["proficiencyGated"], True)
        self.assertEqual(posture["proficiencyGateSource"], "assessment")

    def test_ungated_gate_leaves_routes_and_preview_unchanged(self):
        legacy = compile_prompt_plan(_grammar_bootstrap())
        gated_off = compile_prompt_plan(_grammar_bootstrap(), proficiency_gate=_UNGATED_ASSESSED)
        self.assertEqual(legacy.targets, gated_off.targets)
        grammar_routes = {t.feedback_route for t in legacy.targets if t.kind == "grammar_rule"}
        self.assertEqual(grammar_routes, {"prompt_first"})
        preview = serialize_plan_preview(gated_off)
        self.assertNotIn("proficiencyGated", preview["correctionPosture"])


class GatedRenderTestCase(unittest.TestCase):
    """Byte-identical when the gate is None; gated stance line when gated."""

    def test_none_gate_is_byte_identical(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                self.assertEqual(
                    render_assignment_prompt(compile_prompt_plan(_grammar_bootstrap()), surface),
                    render_assignment_prompt(
                        compile_prompt_plan(_grammar_bootstrap(), proficiency_gate=None), surface
                    ),
                )

    def test_gated_render_swaps_the_repair_directives(self):
        prompt = render_assignment_prompt(
            compile_prompt_plan(_grammar_bootstrap(), proficiency_gate=_GATED), "text"
        )
        self.assertIn("model the correct form", prompt)
        self.assertNotIn("self-correct on the first slip", prompt)

    def test_resolve_seam_none_gate_is_byte_identical(self):
        with mock.patch.dict(os.environ, _FLAGS_OFF, clear=False):
            self.assertEqual(
                resolve_assignment_system_prompt(_grammar_bootstrap(), surface="text"),
                resolve_assignment_system_prompt(
                    _grammar_bootstrap(), surface="text", proficiency_gate=None
                ),
            )


class ReaderTestCase(unittest.TestCase):
    """compute_student_proficiency_gate: flag-gated outside the try, fail-open inside."""

    def test_flag_off_does_zero_reads(self):
        db = mock.Mock()
        with mock.patch.dict(
            os.environ, {"PEDAGOGY_ENGINE_PROFICIENCY_GATE": ""}, clear=False
        ):
            self.assertIsNone(compute_student_proficiency_gate(db, "uid-1"))
        db.get_user_profile_context.assert_not_called()

    def test_flag_on_reads_profile_and_gates(self):
        db = mock.Mock()
        db.get_user_profile_context.return_value = {
            "results": {"proficiency_level": "Novice Mid"}
        }
        with mock.patch.dict(
            os.environ, {"PEDAGOGY_ENGINE_PROFICIENCY_GATE": "1"}, clear=False
        ):
            gate = compute_student_proficiency_gate(db, "uid-1")
        self.assertEqual(gate, ProficiencyGate(True, "novice", "assessment"))
        db.get_user_profile_context.assert_called_once_with("uid-1")

    def test_missing_uid_and_db_failure_degrade_to_none(self):
        db = mock.Mock()
        db.get_user_profile_context.side_effect = RuntimeError("boom")
        with mock.patch.dict(
            os.environ, {"PEDAGOGY_ENGINE_PROFICIENCY_GATE": "1"}, clear=False
        ):
            self.assertIsNone(compute_student_proficiency_gate(db, ""))
            self.assertIsNone(compute_student_proficiency_gate(db, "uid-1"))


if __name__ == "__main__":
    unittest.main()
