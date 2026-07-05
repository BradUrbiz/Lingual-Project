"""Young-learner D6 — session shape as a band parameter.

Covers the pure age-only shape key (deliberately narrower than D2's cap key —
an assessed-novice ADULT is NOT shaped), the three arc stance lines, the
default-template bounded-close form swap (scripted untouched), plan/preview
threading, byte-identical-off rendering, and the resolve seam.
"""

from __future__ import annotations

import os
import unittest
from unittest import mock

from backend.services.pedagogy.integration import resolve_assignment_system_prompt
from backend.services.pedagogy.plan import compile_prompt_plan, serialize_plan_preview
from backend.services.pedagogy.proficiency_gate import UNGATED, ProficiencyGate
from backend.services.pedagogy.render.assignment_prompt import render_assignment_prompt
from backend.services.pedagogy.session_shape import (
    BOUNDED_CLOSE_PHASE,
    BOUNDED_COMPLETION,
    session_shape_lines,
    session_shaped,
)

_SHAPED_CHILD = ProficiencyGate(False, "established", "assessment", age_years=10)
_GATED_CHILD = ProficiencyGate(True, "novice", "age_proxy", age_years=9)
_GATED_ADULT = ProficiencyGate(True, "novice", "assessment")  # no age: NOT shaped
_ADULT = ProficiencyGate(False, "established", "assessment")

_UNBOUNDED_CLOSE = "Close only after the learner has clearly demonstrated"
_SCRIPTED_CLOSE = "Close with a quick re-performance"

_FLAGS_OFF = {
    "PEDAGOGY_ENGINE_PROMOTE_BACK": "",
    "PEDAGOGY_ENGINE_COACH_CHIPS": "",
    "PEDAGOGY_ENGINE_ASR_POSTURE": "",
    "PEDAGOGY_ENGINE_SCRIPTED_TASKS": "",
    "PEDAGOGY_ENGINE_COMPLEXITY_CAP": "",
    "PEDAGOGY_ENGINE_SESSION_SHAPE": "",
}


def _grammar_bootstrap(task_type: str = "information_gap"):
    return {
        "systemPromptPreview": "Base prompt",
        "assignment": {"title": "Restaurant", "taskType": task_type},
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


class SessionShapedTestCase(unittest.TestCase):
    """shaped = age_years 1..12 ONLY; no proficiency arm; total on junk."""

    def test_child_age_shapes_on_any_gate_branch(self):
        self.assertTrue(session_shaped(_SHAPED_CHILD))
        self.assertTrue(session_shaped(_GATED_CHILD))

    def test_gated_adult_is_not_shaped(self):
        # THE load-bearing D6-vs-D2 difference: an assessed-novice adult is
        # D1-gated (and D2-capped) but has no attention-span evidence — the
        # shape key has no `gated` arm.
        self.assertFalse(session_shaped(_GATED_ADULT))

    def test_unshaped_cases(self):
        self.assertFalse(session_shaped(_ADULT))
        self.assertFalse(session_shaped(ProficiencyGate(False, "established", "assessment", age_years=13)))
        self.assertFalse(session_shaped(UNGATED))
        self.assertFalse(session_shaped(None))

    def test_bool_age_does_not_shape(self):
        # bool is an int subclass; True must not read as age 1.
        self.assertFalse(session_shaped(ProficiencyGate(False, "established", "assessment", age_years=True)))

    def test_total_on_junk(self):
        for junk in ("junk", 7, object(), {"age_years": 5}):
            with self.subTest(junk=junk):
                session_shaped(junk)  # must not raise
        self.assertFalse(session_shaped("junk"))


class ShapeLinesTestCase(unittest.TestCase):
    def test_three_arc_lines(self):
        lines = session_shape_lines()
        self.assertEqual(len(lines), 3)
        self.assertIn("one scene and one small goal", lines[0])
        self.assertIn("12-16 learner turns", lines[1])
        self.assertIn("same task shape", lines[2])

    def test_returns_a_fresh_list(self):
        first = session_shape_lines()
        first.append("mutation")
        self.assertEqual(len(session_shape_lines()), 3)


class ShapedPlanTestCase(unittest.TestCase):
    """compile_prompt_plan ANDs the flag with the key; D1 routes independent."""

    def test_shaped_plan_keeps_d1_routes_independent(self):
        plan = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=True
        )
        self.assertTrue(plan.session_shaped)
        grammar_routes = {t.feedback_route for t in plan.targets if t.kind == "grammar_rule"}
        self.assertEqual(grammar_routes, {"prompt_first"})

    def test_flag_off_or_gate_absent_or_adult_is_unshaped(self):
        self.assertFalse(
            compile_prompt_plan(
                _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=False
            ).session_shaped
        )
        self.assertFalse(
            compile_prompt_plan(_grammar_bootstrap(), session_shape=True).session_shaped
        )
        self.assertFalse(
            compile_prompt_plan(
                _grammar_bootstrap(), proficiency_gate=_GATED_ADULT, session_shape=True
            ).session_shaped
        )

    def test_preview_session_shape_key(self):
        shaped = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=True
        )
        self.assertEqual(
            serialize_plan_preview(shaped)["sessionShape"],
            {"shaped": True, "source": "age"},
        )

    def test_preview_has_no_key_when_unshaped(self):
        plan = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=False
        )
        self.assertNotIn("sessionShape", serialize_plan_preview(plan))


class ShapedRenderTestCase(unittest.TestCase):
    """Byte-identical off; arc lines + bounded close swap when shaped."""

    def test_unshaped_render_is_byte_identical(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                base = render_assignment_prompt(compile_prompt_plan(_grammar_bootstrap()), surface)
                for plan in (
                    compile_prompt_plan(
                        _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=False
                    ),
                    compile_prompt_plan(
                        _grammar_bootstrap(), proficiency_gate=_ADULT, session_shape=True
                    ),
                ):
                    self.assertEqual(render_assignment_prompt(plan, surface), base)

    def test_gated_adult_render_unchanged_by_the_flag(self):
        # A gated adult's prompt already differs from the no-gate base via D1
        # (recast-first floor) — the D6 assertion is that the flag adds NOTHING
        # for them: shape=True vs shape=False with the same gate is identical.
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                self.assertEqual(
                    render_assignment_prompt(
                        compile_prompt_plan(
                            _grammar_bootstrap(), proficiency_gate=_GATED_ADULT, session_shape=True
                        ),
                        surface,
                    ),
                    render_assignment_prompt(
                        compile_prompt_plan(
                            _grammar_bootstrap(), proficiency_gate=_GATED_ADULT, session_shape=False
                        ),
                        surface,
                    ),
                )

    def test_shaped_render_has_arc_lines_on_both_surfaces(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                prompt = render_assignment_prompt(
                    compile_prompt_plan(
                        _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=True
                    ),
                    surface,
                )
                for line in session_shape_lines():
                    self.assertIn(line, prompt)

    def test_shaped_render_swaps_the_unbounded_close(self):
        shaped = render_assignment_prompt(
            compile_prompt_plan(
                _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=True
            ),
            "text",
        )
        self.assertNotIn(_UNBOUNDED_CLOSE, shaped)
        self.assertIn(BOUNDED_CLOSE_PHASE, shaped)
        self.assertIn(BOUNDED_COMPLETION, shaped)
        unshaped = render_assignment_prompt(compile_prompt_plan(_grammar_bootstrap()), "text")
        self.assertIn(_UNBOUNDED_CLOSE, unshaped)
        self.assertNotIn(BOUNDED_CLOSE_PHASE, unshaped)

    def test_scripted_template_untouched_but_stance_shaped(self):
        prompt = render_assignment_prompt(
            compile_prompt_plan(
                _grammar_bootstrap(task_type="scripted_practice"),
                proficiency_gate=_SHAPED_CHILD,
                scripted_tasks=True,
                session_shape=True,
            ),
            "text",
            scripted_tasks=True,
        )
        self.assertIn(_SCRIPTED_CLOSE, prompt)
        self.assertNotIn(BOUNDED_CLOSE_PHASE, prompt)
        for line in session_shape_lines():
            self.assertIn(line, prompt)

    def test_repeated_render_is_pure(self):
        # The close swap must not mutate the shared module-level rule dict:
        # a shaped render followed by an unshaped one must leave the
        # unbounded close intact, and shaped renders must be repeatable.
        shaped_plan = compile_prompt_plan(
            _grammar_bootstrap(), proficiency_gate=_SHAPED_CHILD, session_shape=True
        )
        first = render_assignment_prompt(shaped_plan, "text")
        self.assertEqual(render_assignment_prompt(shaped_plan, "text"), first)
        unshaped = render_assignment_prompt(compile_prompt_plan(_grammar_bootstrap()), "text")
        self.assertIn(_UNBOUNDED_CLOSE, unshaped)


class ResolveSeamTestCase(unittest.TestCase):
    """The env flag is read only at the integration seam."""

    def test_flag_off_seam_is_byte_identical_even_with_child_gate(self):
        with mock.patch.dict(os.environ, _FLAGS_OFF, clear=False):
            self.assertEqual(
                resolve_assignment_system_prompt(
                    _grammar_bootstrap(), surface="text", proficiency_gate=_SHAPED_CHILD
                ),
                resolve_assignment_system_prompt(_grammar_bootstrap(), surface="text"),
            )

    def test_flag_on_seam_threads_the_shape(self):
        flags = dict(_FLAGS_OFF, PEDAGOGY_ENGINE_SESSION_SHAPE="1")
        with mock.patch.dict(os.environ, flags, clear=False):
            prompt = resolve_assignment_system_prompt(
                _grammar_bootstrap(), surface="voice", proficiency_gate=_SHAPED_CHILD
            )
            self.assertIn("12-16 learner turns", prompt)
            self.assertIn(BOUNDED_CLOSE_PHASE, prompt)
            unshaped = resolve_assignment_system_prompt(
                _grammar_bootstrap(), surface="voice", proficiency_gate=_GATED_ADULT
            )
            self.assertNotIn("12-16 learner turns", unshaped)


if __name__ == "__main__":
    unittest.main()
