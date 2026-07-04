"""Young-learner D4 — child ASR posture.

Covers the pure ``asr_stance_lines`` module, the flag helper, the render-seam
threading (voice-only, gated vs ungated, byte-identical off), the
``decide_promote_back`` coach-track threshold delta, and the
``coach_chip_service`` wiring (gate read, caution line, fail-open on reader
failure, zero extra reads when the flag is off).
"""

from __future__ import annotations

import os
import unittest
from unittest import mock

from backend.services.pedagogy.asr_posture import asr_stance_lines
from backend.services.pedagogy.integration import (
    asr_posture_enabled,
    resolve_assignment_system_prompt,
)
from backend.services.pedagogy.plan import compile_prompt_plan
from backend.services.pedagogy.promote_back import decide_promote_back
from backend.services.pedagogy.proficiency_gate import ProficiencyGate
from backend.services.pedagogy.render.assignment_prompt import render_assignment_prompt

_GATED = ProficiencyGate(gated=True, tier="novice", source="assessment")
_UNGATED = ProficiencyGate(gated=False, tier="established", source="assessment")

_BASELINE_LINE = "never treat a possible mishearing as a learner error"
_RETRY_LINE = "never repeat your question or model sentence word-for-word"
_MOVE_ON_LINE = "accept it and move on"

_FLAGS_OFF = {
    "PEDAGOGY_ENGINE_PROMOTE_BACK": "",
    "PEDAGOGY_ENGINE_COACH_CHIPS": "",
    "PEDAGOGY_ENGINE_ASR_POSTURE": "",
}


def _bootstrap():
    return {
        "systemPromptPreview": "Base prompt",
        "assignment": {"title": "Cafe drill", "taskType": "information_gap"},
        "mapping": {
            "targetExpressions": ["Could I have a coffee, please?"],
            "feedbackPolicy": {"mode": "balanced"},
        },
        "class": {"name": "English 3"},
        "curriculum": {"pedagogy": {"evidence": {"minTurns": 4}}},
    }


class AsrStanceLinesTestCase(unittest.TestCase):
    """The pure module: total, voice-only, gated escalation."""

    def test_text_surface_is_always_empty(self):
        self.assertEqual(asr_stance_lines(False, "text"), [])
        self.assertEqual(asr_stance_lines(True, "text"), [])

    def test_unknown_surface_is_empty(self):
        self.assertEqual(asr_stance_lines(True, "carrier_pigeon"), [])

    def test_ungated_voice_has_only_the_baseline_line(self):
        lines = asr_stance_lines(False, "voice")
        self.assertEqual(len(lines), 1)
        self.assertIn(_BASELINE_LINE, lines[0])

    def test_gated_voice_adds_retry_and_move_on_lines(self):
        lines = asr_stance_lines(True, "voice")
        self.assertEqual(len(lines), 3)
        self.assertIn(_BASELINE_LINE, lines[0])
        self.assertIn(_RETRY_LINE, lines[1])
        self.assertIn(_MOVE_ON_LINE, lines[2])


class AsrPostureEnabledTestCase(unittest.TestCase):
    def test_truthy_values_enable(self):
        for v in ("1", "true", "YES", "on"):
            with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_ASR_POSTURE": v}):
                self.assertTrue(asr_posture_enabled())

    def test_absent_or_falsey_disables(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PEDAGOGY_ENGINE_ASR_POSTURE", None)
            self.assertFalse(asr_posture_enabled())
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_ASR_POSTURE": "0"}):
            self.assertFalse(asr_posture_enabled())


class RenderThreadingTestCase(unittest.TestCase):
    """render_assignment_prompt's asr_posture kwarg."""

    def test_text_surface_byte_identical_flag_on_vs_off(self):
        plan = compile_prompt_plan(_bootstrap(), proficiency_gate=_GATED)
        off = render_assignment_prompt(plan, "text", asr_posture=False)
        on = render_assignment_prompt(plan, "text", asr_posture=True)
        self.assertEqual(off, on)
        self.assertNotIn(_BASELINE_LINE, off)

    def test_voice_surface_byte_identical_when_flag_off(self):
        plan_ungated = compile_prompt_plan(_bootstrap())
        plan_gated = compile_prompt_plan(_bootstrap(), proficiency_gate=_GATED)
        for plan in (plan_ungated, plan_gated):
            with self.subTest(gated=plan.proficiency_gate):
                default = render_assignment_prompt(plan, "voice")
                explicit_off = render_assignment_prompt(plan, "voice", asr_posture=False)
                self.assertEqual(default, explicit_off)
                self.assertNotIn(_BASELINE_LINE, default)

    def test_voice_surface_flag_on_ungated_has_only_baseline_line(self):
        plan = compile_prompt_plan(_bootstrap())  # proficiency_gate=None -> ungated
        prompt = render_assignment_prompt(plan, "voice", asr_posture=True)
        self.assertIn(_BASELINE_LINE, prompt)
        self.assertNotIn(_RETRY_LINE, prompt)

    def test_voice_surface_flag_on_gated_has_baseline_and_retry_lines(self):
        plan = compile_prompt_plan(_bootstrap(), proficiency_gate=_GATED)
        prompt = render_assignment_prompt(plan, "voice", asr_posture=True)
        self.assertIn(_BASELINE_LINE, prompt)
        self.assertIn(_RETRY_LINE, prompt)
        self.assertIn(_MOVE_ON_LINE, prompt)

    def test_established_gate_on_voice_is_still_baseline_only(self):
        plan = compile_prompt_plan(_bootstrap(), proficiency_gate=_UNGATED)
        prompt = render_assignment_prompt(plan, "voice", asr_posture=True)
        self.assertIn(_BASELINE_LINE, prompt)
        self.assertNotIn(_RETRY_LINE, prompt)

    def test_resolve_seam_threads_the_flag(self):
        with mock.patch.dict(os.environ, {**_FLAGS_OFF, "PEDAGOGY_ENGINE_ASR_POSTURE": "1"}):
            prompt = resolve_assignment_system_prompt(_bootstrap(), surface="voice")
        self.assertIn(_BASELINE_LINE, prompt)

    def test_resolve_seam_flag_off_is_byte_identical(self):
        with mock.patch.dict(os.environ, _FLAGS_OFF):
            off = resolve_assignment_system_prompt(_bootstrap(), surface="voice")
        with mock.patch.dict(os.environ, {**_FLAGS_OFF, "PEDAGOGY_ENGINE_ASR_POSTURE": "0"}):
            explicit_off = resolve_assignment_system_prompt(_bootstrap(), surface="voice")
        self.assertEqual(off, explicit_off)
        self.assertNotIn(_BASELINE_LINE, off)


class PromoteBackThresholdDeltaTestCase(unittest.TestCase):
    def _chip(self, **over):
        base = {"utterance": "Yo va al tienda", "better": "Yo voy a la tienda",
                "why": "ir is irregular", "target": None, "confidence_caveat": False}
        base.update(over)
        return base

    def test_default_delta_zero_is_unchanged(self):
        # Hard target, balanced mode: threshold 1 -> promotes on the first count.
        d, _ = decide_promote_back({}, self._chip(target="focus_grammar:ir"),
                                    {"mode": "balanced"}, turn_index=0)
        self.assertTrue(d.promote)

    def test_threshold_delta_requires_one_more_repeat_hard_target(self):
        chip = self._chip(target="focus_grammar:ir")  # balanced hard threshold 1 -> +1 = 2
        d1, state = decide_promote_back({}, chip, {"mode": "balanced"}, turn_index=0, threshold_delta=1)
        self.assertFalse(d1.promote)  # count 1 < 2
        d2, state = decide_promote_back(state, chip, {"mode": "balanced"}, turn_index=4, threshold_delta=1)
        self.assertTrue(d2.promote)  # count 2 >= 2

    def test_threshold_delta_requires_one_more_repeat_regular(self):
        chip = self._chip(target=None, better="voy")  # balanced regular threshold 2 -> +1 = 3
        state = {}
        d1, state = decide_promote_back(state, chip, {"mode": "balanced"}, turn_index=0, threshold_delta=1)
        self.assertFalse(d1.promote)
        d2, state = decide_promote_back(state, chip, {"mode": "balanced"}, turn_index=4, threshold_delta=1)
        self.assertFalse(d2.promote)  # count 2 < 3
        d3, state = decide_promote_back(state, chip, {"mode": "balanced"}, turn_index=8, threshold_delta=1)
        self.assertTrue(d3.promote)  # count 3 >= 3


# ---------------------------------------------------------------------------
# coach_chip_service wiring: gate read, caution line, fail-open, zero-reads-off.
# ---------------------------------------------------------------------------

_HARD_CHIP_JSON = (
    '{"chip": {"utterance":"Yo va al tienda","better":"Yo voy a la tienda",'
    '"why":"ir is irregular","target":"focus_grammar:ir","confidence_caveat":false}}'
)
_CORR_EVENTS = [{"turn_index": 0, "event_type": "metric.repeated_error"}]
_CHIP_BOOTSTRAP = {
    "mapping": {
        "targetExpressions": ["expression:ordering"],
        "targetVocabulary": [],
        "focusGrammar": ["focus_grammar:ir"],
        "feedbackPolicy": {"mode": "balanced"},
    }
}
_CHIP_SESSION = {
    "id": "sess-1",
    "student_uid": "student-1",
    "assignment_id": "asg-1",
    "modality": "voice",
    "ui_language": "en",
    "transcript_ref": {"chat_id": "chat-1"},
    "analysis_state": {},
}
_CHIP_CHAT = {
    "id": "chat-1",
    "messages": [
        {"role": "assistant", "content": "¿Qué hiciste?"},
        {"role": "user", "content": "Yo va al tienda"},
    ],
}


class _FakeOpenAI:
    def __init__(self, content=_HARD_CHIP_JSON):
        self._content = content
        self.create_calls = 0
        self.last_messages = None
        outer = self

        class _Completions:
            def create(self, *a, **kw):
                outer.create_calls += 1
                outer.last_messages = kw.get("messages")
                msg = type("M", (), {"content": outer._content})()
                return type("R", (), {"choices": [type("C", (), {"message": msg})()]})()

        self.chat = type("Chat", (), {"completions": _Completions()})()


class _FakeDb:
    def __init__(self, session=None, chat=None, events=None, profile_context=None, raise_on=None):
        self._session = dict(session) if session else None
        self._chat = chat
        self._events = events or []
        self._profile_context = profile_context if profile_context is not None else {}
        self._raise_on = raise_on or set()
        self.updates = []
        self.profile_reads = 0

    def get_practice_session(self, session_id):
        return self._session

    def get_chat_session(self, uid, chat_id):
        return self._chat

    def update_practice_session_analysis_state(self, session_id, analysis_state, *, sql_engine=None):
        self.updates.append({"analysis_state": analysis_state})
        if isinstance(self._session, dict):
            self._session["analysis_state"] = analysis_state

    def list_session_learning_events(self, session_id):
        return list(self._events)

    def get_user_profile_context(self, uid):
        self.profile_reads += 1
        if "get_user_profile_context" in self._raise_on:
            raise RuntimeError("profile down")
        return self._profile_context


class _FakeDeps:
    def __init__(self, db, client):
        self.db = db
        self.sql_engine = None
        self._client = client

    def get_openai_client(self):
        return self._client


def _flags(*, asr_posture: bool):
    return mock.patch.dict(os.environ, {
        "PEDAGOGY_ENGINE_COACH_CHIPS": "1",
        "PEDAGOGY_ENGINE_PROMOTE_BACK": "1",
        "PEDAGOGY_ENGINE_ASR_POSTURE": "1" if asr_posture else "0",
        # D4 rides the D1 reader as-is, so exercising the gated path needs the
        # D1 flag on too — this is the documented reuse, not a test workaround.
        "PEDAGOGY_ENGINE_PROFICIENCY_GATE": "1" if asr_posture else "0",
    })


class GenerateCoachChipAsrPostureTestCase(unittest.TestCase):
    def test_flag_off_does_zero_gate_reads_and_keeps_thresholds(self):
        from backend.services.coach_chip_service import generate_coach_chip

        db = _FakeDb(session=dict(_CHIP_SESSION), chat=_CHIP_CHAT, events=_CORR_EVENTS,
                     profile_context={"results": {"proficiency_level": "Novice Mid"}})
        client = _FakeOpenAI()
        with _flags(asr_posture=False):
            chip = generate_coach_chip(_FakeDeps(db, client), _CHIP_BOOTSTRAP, "student-1", "sess-1", 0)
        self.assertEqual(db.profile_reads, 0)
        self.assertTrue(chip["promote"])  # unaffected: hard threshold 1, promotes on first count
        self.assertNotIn("recognition errors", client.last_messages[0]["content"])

    def test_flag_on_but_established_reads_gate_and_behaves_like_off(self):
        from backend.services.coach_chip_service import generate_coach_chip

        db = _FakeDb(session=dict(_CHIP_SESSION), chat=_CHIP_CHAT, events=_CORR_EVENTS,
                     profile_context={"results": {"proficiency_level": "Intermediate Mid"}})
        client = _FakeOpenAI()
        with _flags(asr_posture=True):
            chip = generate_coach_chip(_FakeDeps(db, client), _CHIP_BOOTSTRAP, "student-1", "sess-1", 0)
        self.assertEqual(db.profile_reads, 1)
        self.assertTrue(chip["promote"])
        self.assertNotIn("recognition errors", client.last_messages[0]["content"])

    def test_flag_on_and_gated_adds_caution_line_and_raises_the_threshold(self):
        from backend.services.coach_chip_service import generate_coach_chip

        db = _FakeDb(session=dict(_CHIP_SESSION), chat=_CHIP_CHAT, events=_CORR_EVENTS,
                     profile_context={"results": {"proficiency_level": "Novice Mid"}})
        client = _FakeOpenAI()
        with _flags(asr_posture=True):
            chip = generate_coach_chip(_FakeDeps(db, client), _CHIP_BOOTSTRAP, "student-1", "sess-1", 0)
        self.assertEqual(db.profile_reads, 1)
        self.assertNotIn("promote", chip)  # threshold raised to 2: count 1 does not promote
        self.assertIn("recognition errors", client.last_messages[0]["content"])

    def test_reader_exception_degrades_to_ungated_never_500(self):
        from backend.services.coach_chip_service import generate_coach_chip

        db = _FakeDb(session=dict(_CHIP_SESSION), chat=_CHIP_CHAT, events=_CORR_EVENTS)
        client = _FakeOpenAI()
        with _flags(asr_posture=True), mock.patch(
            "backend.services.practice_analytics.compute_student_proficiency_gate",
            side_effect=RuntimeError("boom"),
        ):
            chip = generate_coach_chip(_FakeDeps(db, client), _CHIP_BOOTSTRAP, "student-1", "sess-1", 0)
        self.assertIsNotNone(chip)
        self.assertTrue(chip["promote"])  # ungated -> threshold 1, promotes
        self.assertNotIn("recognition errors", client.last_messages[0]["content"])


if __name__ == "__main__":
    unittest.main()
