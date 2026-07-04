"""Young-learner D3 — the scripted_practice task family.

Covers the flag helper, the template's script-lines/retry/short-turn content,
the output-policy early-return floor (and that it survives the evidence/mode
bumps), the selective task_type passthrough at the three render sites (with a
byte-identity guard for the four legacy types), and the PG model/migration
constraint swap. Route-level (create + list) coverage lives in
test_curriculum_admin_routes.py alongside the other assignment-creation tests.
"""

from __future__ import annotations

import os
import unittest
from types import SimpleNamespace
from unittest import mock

from backend.services.assignment_resolver import (
    build_task_template_prompt,
    resolve_assignment_bootstrap,
)
from backend.services.pedagogy.integration import scripted_tasks_enabled
from backend.services.pedagogy.plan import compile_prompt_plan
from backend.services.pedagogy.policies import _derived_output_policy_defaults, normalize_output_policy
from backend.services.pedagogy.render.assignment_prompt import render_assignment_prompt

_DEFAULT_HEADLINE = (
    "Treat the exchange as an assignment-guided conversation where the learner must stay "
    "inside the scenario, respond naturally, and build toward the assignment goals."
)
_INFO_GAP_HEADLINE = (
    "Treat the exchange as an information-gap task where the learner must uncover missing "
    "details through targeted questions and confirmations."
)
_SCRIPTED_HEADLINE = "scripted repeat-after practice"


class ScriptedTasksEnabledTestCase(unittest.TestCase):
    def test_truthy_values_enable(self):
        for v in ("1", "true", "YES", "on"):
            with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_SCRIPTED_TASKS": v}):
                self.assertTrue(scripted_tasks_enabled())

    def test_absent_or_falsey_disables(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PEDAGOGY_ENGINE_SCRIPTED_TASKS", None)
            self.assertFalse(scripted_tasks_enabled())
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_SCRIPTED_TASKS": "0"}):
            self.assertFalse(scripted_tasks_enabled())


class TaskTemplateScriptedPracticeTestCase(unittest.TestCase):
    """build_task_template_prompt's scripted_practice branch."""

    def test_headline_phases_and_completion_render(self):
        prompt = build_task_template_prompt(
            task_type="scripted_practice",
            assignment={},
            curriculum={},
            pedagogy={},
            mapping={"targetExpressions": ["Could I have a coffee, please?"]},
        )
        self.assertIn(_SCRIPTED_HEADLINE, prompt)
        self.assertIn("Phase 1:", prompt)
        self.assertIn("model the first script line clearly", prompt)
        self.assertIn("Phase 2:", prompt)
        self.assertIn("one short variation", prompt)
        self.assertIn("Phase 3:", prompt)
        self.assertIn("re-performance", prompt)
        self.assertIn("Completion gate:", prompt)

    def test_script_lines_enumerate_expressions_then_vocabulary(self):
        prompt = build_task_template_prompt(
            task_type="scripted_practice",
            assignment={},
            curriculum={},
            pedagogy={},
            mapping={
                "targetExpressions": ["Could I have a coffee, please?", "That's all, thank you."],
                "targetVocabulary": ["receipt"],
            },
        )
        self.assertIn(
            "Script lines, in order: 1) Could I have a coffee, please? "
            "2) That's all, thank you. 3) receipt",
            prompt,
        )

    def test_retry_rule_and_short_turn_allowance_present(self):
        prompt = build_task_template_prompt(
            task_type="scripted_practice",
            assignment={},
            curriculum={},
            pedagogy={},
            mapping={"targetExpressions": ["Could I have a coffee, please?"]},
        )
        self.assertIn("model the line once more slowly", prompt)
        self.assertIn("never ask the learner to", prompt)
        self.assertIn("more than twice in a row", prompt)
        self.assertIn("Single-line learner turns are correct here", prompt)
        self.assertIn("do not press for longer turns during repeats", prompt)

    def test_no_targets_still_carries_retry_and_short_turn_lines(self):
        # Script-lines line is skipped when there is nothing to enumerate, but
        # the retry rule and short-turn allowance are unconditional additions.
        prompt = build_task_template_prompt(
            task_type="scripted_practice", assignment={}, curriculum={}, pedagogy={}, mapping={},
        )
        self.assertNotIn("Script lines, in order:", prompt)
        self.assertIn("model the line once more slowly", prompt)
        self.assertIn("Single-line learner turns are correct here", prompt)

    def test_legacy_types_do_not_get_scripted_extras(self):
        prompt = build_task_template_prompt(
            task_type="decision_making",
            assignment={},
            curriculum={},
            pedagogy={},
            mapping={"targetExpressions": ["ignored"]},
        )
        self.assertNotIn("Script lines, in order:", prompt)
        self.assertNotIn("Single-line learner turns are correct here", prompt)


class OutputPolicyScriptedEarlyReturnTestCase(unittest.TestCase):
    """policies._derived_output_policy_defaults early-returns for scripted_practice."""

    def test_floor_is_3_light_true(self):
        derived = _derived_output_policy_defaults(task_type="scripted_practice")
        self.assertEqual(derived["min_student_turn_words"], 3)
        self.assertEqual(derived["follow_up_pressure"], "light")
        self.assertTrue(derived["allow_clarification_requests"])

    def test_evidence_min_turns_does_not_re_raise_the_floor(self):
        derived = _derived_output_policy_defaults(
            task_type="scripted_practice", evidence={"minTurns": 8},
        )
        self.assertEqual(derived["min_student_turn_words"], 3)

    def test_accuracy_first_mode_does_not_re_raise_the_floor(self):
        derived = _derived_output_policy_defaults(
            task_type="scripted_practice", feedback_mode="accuracy_first",
        )
        self.assertEqual(derived["min_student_turn_words"], 3)
        self.assertEqual(derived["follow_up_pressure"], "light")

    def test_teacher_explicit_output_policy_still_overrides(self):
        normalized = normalize_output_policy(
            {"minStudentTurnWords": 12, "followUpPressure": "high"},
            task_type="scripted_practice",
        )
        self.assertEqual(normalized["min_student_turn_words"], 12)
        self.assertEqual(normalized["follow_up_pressure"], "high")


def _bootstrap(task_type: str) -> dict:
    return {
        "systemPromptPreview": "Base prompt",
        "assignment": {"title": "Cafe drill", "taskType": task_type},
        "mapping": {
            "targetExpressions": ["Could I have a coffee, please?"],
            "targetVocabulary": ["receipt"],
            "feedbackPolicy": {"mode": "balanced"},
        },
        "class": {"name": "English 3"},
        "curriculum": {"pedagogy": {"evidence": {"minTurns": 4}}},
    }


class CompilePromptPlanScriptedTestCase(unittest.TestCase):
    """The selective task_type passthrough in plan.compile_prompt_plan."""

    def test_scripted_practice_plan_floors_output_policy(self):
        plan = compile_prompt_plan(_bootstrap("scripted_practice"), scripted_tasks=True)
        self.assertEqual(plan.output_policy["min_student_turn_words"], 3)
        self.assertEqual(plan.output_policy["follow_up_pressure"], "light")
        self.assertTrue(plan.output_policy["allow_clarification_requests"])

    def test_scripted_row_with_flag_off_derives_like_before_the_change(self):
        # Rollback lever: scripted_tasks=False (the default) must keep even a
        # persisted scripted row on the dead task_type="" derivation.
        plan = compile_prompt_plan(_bootstrap("scripted_practice"))
        self.assertEqual(plan.output_policy["min_student_turn_words"], 8)
        self.assertEqual(plan.output_policy["follow_up_pressure"], "balanced")

    def test_legacy_type_output_policy_stays_on_the_dead_default(self):
        # opinion_gap would normally derive 10/high; the dead task_type="" quirk
        # keeps it at the plain default (8/balanced) — preserved on purpose.
        plan = compile_prompt_plan(_bootstrap("opinion_gap"))
        self.assertEqual(plan.output_policy["min_student_turn_words"], 8)
        self.assertEqual(plan.output_policy["follow_up_pressure"], "balanced")


class RenderByteIdentityTestCase(unittest.TestCase):
    """The load-bearing selective passthrough: legacy prompts stay untouched;
    scripted_practice is the first task type whose template actually fires."""

    def test_legacy_type_still_renders_the_default_template(self):
        for surface in ("text", "voice"):
            with self.subTest(surface=surface):
                prompt = render_assignment_prompt(
                    compile_prompt_plan(_bootstrap("information_gap")), surface,
                )
                self.assertIn(_DEFAULT_HEADLINE, prompt)
                self.assertNotIn(_INFO_GAP_HEADLINE, prompt)
                self.assertNotIn("Script lines, in order:", prompt)

    def test_custom_prompt_and_other_legacy_types_unaffected(self):
        for legacy_type in ("information_gap", "opinion_gap", "decision_making"):
            with self.subTest(task_type=legacy_type):
                prompt = render_assignment_prompt(compile_prompt_plan(_bootstrap(legacy_type)), "text")
                self.assertIn(_DEFAULT_HEADLINE, prompt)

    def test_scripted_practice_renders_its_own_template(self):
        prompt = render_assignment_prompt(
            compile_prompt_plan(_bootstrap("scripted_practice"), scripted_tasks=True),
            "text",
            scripted_tasks=True,
        )
        self.assertIn(_SCRIPTED_HEADLINE, prompt)
        self.assertNotIn(_DEFAULT_HEADLINE, prompt)
        self.assertIn("Script lines, in order:", prompt)
        self.assertIn("~3+ word", prompt)  # output policy floor rendered into TUTOR STANCE

    def test_scripted_row_renders_default_template_when_flag_off(self):
        # Codex review finding (2026-07-05): with the flag off, a persisted
        # scripted row must render exactly like before the change — the flag
        # flip is a template rollback lever, not just a creation gate.
        scripted_off = render_assignment_prompt(
            compile_prompt_plan(_bootstrap("scripted_practice")), "text",
        )
        self.assertIn(_DEFAULT_HEADLINE, scripted_off)
        self.assertNotIn(_SCRIPTED_HEADLINE, scripted_off)
        self.assertNotIn("Script lines, in order:", scripted_off)
        # Byte-identical to a legacy-type row with the same content (both ride
        # the dead task_type="" derivation; only the spine's persisted fields
        # could differ, and _bootstrap varies nothing but taskType).
        legacy = render_assignment_prompt(
            compile_prompt_plan(_bootstrap("decision_making")), "text",
        )
        self.assertEqual(
            scripted_off.replace("scripted_practice", "decision_making"), legacy
        )

    def test_seam_threads_the_env_flag(self):
        from backend.services.pedagogy.integration import resolve_assignment_system_prompt
        bootstrap = {"systemPromptPreview": "BASE", **_bootstrap("scripted_practice")}
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_SCRIPTED_TASKS": "1"}):
            on = resolve_assignment_system_prompt(bootstrap, surface="text")
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_SCRIPTED_TASKS": "0"}):
            off = resolve_assignment_system_prompt(bootstrap, surface="text")
        self.assertIn(_SCRIPTED_HEADLINE, on)
        self.assertIn("Script lines, in order:", on)
        self.assertIn(_DEFAULT_HEADLINE, off)
        self.assertNotIn("Script lines, in order:", off)


class ResolveBootstrapOutputPolicyPassthroughTestCase(unittest.TestCase):
    """assignment_resolver._resolve_canvas_generated_bootstrap's serialize_output_policy call."""

    def _deps(self):
        return SimpleNamespace(db=SimpleNamespace(get_organization=lambda org_id: None))

    def _class_record(self):
        return {
            "id": "class-1", "org_id": "org-1", "name": "English 3",
            "learning_locale": "en-US", "subject": "English", "status": "active",
        }

    def test_scripted_practice_assignment_gets_the_floor(self):
        assignment = {
            "id": "a-1", "org_id": "org-1", "class_id": "class-1",
            "title": "Cafe drill", "status": "published", "task_type": "scripted_practice",
            "generated_scenario": "You are ordering a coffee.",
            "target_expressions": ["Could I have a coffee, please?"],
        }
        bootstrap = resolve_assignment_bootstrap(
            self._deps(), assignment=assignment, class_record=self._class_record(),
        )
        output_policy = bootstrap["mapping"]["outputPolicy"]
        self.assertEqual(output_policy["minStudentTurnWords"], 3)
        self.assertEqual(output_policy["followUpPressure"], "light")

    def test_legacy_assignment_stays_on_the_dead_default(self):
        assignment = {
            "id": "a-2", "org_id": "org-1", "class_id": "class-1",
            "title": "Opinion task", "status": "published", "task_type": "opinion_gap",
            "generated_scenario": "Debate the best weekend plan.",
        }
        bootstrap = resolve_assignment_bootstrap(
            self._deps(), assignment=assignment, class_record=self._class_record(),
        )
        output_policy = bootstrap["mapping"]["outputPolicy"]
        self.assertEqual(output_policy["minStudentTurnWords"], 8)
        self.assertEqual(output_policy["followUpPressure"], "balanced")


class ModelAndMigrationTestCase(unittest.TestCase):
    def test_check_constraint_includes_scripted_practice(self):
        from backend.db.models.assignment import Assignment

        constraint = next(
            c for c in Assignment.__table__.constraints
            if getattr(c, "name", None) == "ck_assignments_task_type"
        )
        self.assertIn("scripted_practice", str(constraint.sqltext))

    def test_migration_file_exists_with_matching_up_and_down_sql(self):
        import importlib

        from backend.db.models.assignment import Assignment

        # The revision filename starts with a digit, so it cannot be named in
        # source-level `import`/`from ... import` syntax — load it dynamically.
        migration = importlib.import_module(
            "backend.db.migrations.versions.0004_scripted_practice_task_type"
        )

        self.assertEqual(migration.revision, "0004_scripted_practice_task_type")
        self.assertEqual(migration.down_revision, "0003_learning_events_payload_gin")
        # BARE name: env.py's target_metadata naming convention wraps op names,
        # so 'task_type' becomes ck_assignments_task_type at execution time —
        # a pre-prefixed name double-wraps and fails (proven on prod 2026-07-05).
        self.assertEqual(migration._CONSTRAINT_NAME, "task_type")
        self.assertIn("scripted_practice", migration._NEW_CHECK)
        self.assertNotIn("scripted_practice", migration._OLD_CHECK)

        constraint = next(
            c for c in Assignment.__table__.constraints
            if getattr(c, "name", None) == "ck_assignments_task_type"
        )
        # The migration's new CHECK SQL matches how the model renders it, so
        # the swap is a clean drop-in for the live constraint.
        self.assertEqual(str(constraint.sqltext), migration._NEW_CHECK)


if __name__ == "__main__":
    unittest.main()
