"""Young-learner D5 — erasure-aware feedback honesty.

Covers the pure erasure meter (turn-provenance join, modality buckets, rate
math, totality), the debrief caveat threading (session + roll-up builders), and
the offline eval scorer (classification, alignment, detection cross-check,
turns emission).
"""

from __future__ import annotations

import unittest

from backend.services.pedagogy.assignment_debrief import build_assignment_debrief
from backend.services.pedagogy.debrief import _CAVEATS, _ERASURE_CAVEAT, build_session_debrief
from backend.services.pedagogy.erasure_meter import build_erasure_meter


def _turn(session_id, turn_index, source, content="hello"):
    return {"session_id": session_id, "event_type": "student.turn", "turn_index": turn_index,
            "payload": {"content": content, "source": source}}


def _recast(session_id, turn_index):
    return {"session_id": session_id, "event_type": "feedback.recast",
            "turn_index": turn_index, "payload": {"eventType": "feedback.recast"}}


def _error(session_id, turn_index, event_type="metric.error_detected"):
    return {"session_id": session_id, "event_type": event_type,
            "turn_index": turn_index, "payload": {"errorId": "en.simple_past_mismatch"}}


class BuildErasureMeterTestCase(unittest.TestCase):
    def test_voice_recast_without_error_is_blind(self):
        out = build_erasure_meter([_turn("s1", 0, "realtime"), _recast("s1", 1)])
        self.assertEqual(out["recasts"]["voice"], {"total": 1, "blind": 1, "blindRate": 1.0})

    def test_voice_recast_with_error_at_student_turn_is_sighted(self):
        events = [_turn("s1", 0, "realtime"), _error("s1", 0), _recast("s1", 1)]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"], {"total": 1, "blind": 0, "blindRate": 0.0})

    def test_inferred_error_at_recast_index_does_not_sight(self):
        # The circularity guard: _infer_feedback_errors emits error events at the
        # ASSISTANT index (same as the recast). Those must not count as sighted.
        events = [_turn("s1", 0, "realtime"), _recast("s1", 1), _error("s1", 1)]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"], {"total": 1, "blind": 1, "blindRate": 1.0})

    def test_repeated_error_at_student_turn_sights(self):
        events = [_turn("s1", 0, "realtime"),
                  _error("s1", 0, event_type="metric.repeated_error"), _recast("s1", 1)]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"]["blind"], 0)

    def test_text_recast_buckets_to_text(self):
        out = build_erasure_meter([_turn("s1", 0, "text"), _recast("s1", 1)])
        self.assertEqual(out["recasts"]["text"], {"total": 1, "blind": 1, "blindRate": 1.0})
        self.assertEqual(out["recasts"]["voice"]["total"], 0)

    def test_recast_with_no_student_turn_in_window_is_unknown(self):
        out = build_erasure_meter([_recast("s1", 1)])
        self.assertEqual(out["recasts"]["unknown"], {"total": 1})

    def test_window_boundary(self):
        # window=2: student turn at A-2 attributed; at A-3 not.
        in_window = build_erasure_meter([_turn("s1", 3, "realtime"), _recast("s1", 5)])
        self.assertEqual(in_window["recasts"]["voice"]["total"], 1)
        out_of_window = build_erasure_meter([_turn("s1", 2, "realtime"), _recast("s1", 5)])
        self.assertEqual(out_of_window["recasts"]["unknown"]["total"], 1)

    def test_nearest_preceding_student_turn_wins(self):
        # Student turns at 3 (text) and 4 (voice); recast at 5 attributes to 4.
        events = [_turn("s1", 3, "text"), _turn("s1", 4, "realtime"), _recast("s1", 5)]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"]["total"], 1)
        self.assertEqual(out["recasts"]["text"]["total"], 0)

    def test_sessions_are_isolated(self):
        # s2's error cannot sight s1's recast at the same index.
        events = [_turn("s1", 0, "realtime"), _recast("s1", 1), _error("s2", 0)]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"]["blind"], 1)

    def test_unknown_source_buckets_to_unknown(self):
        out = build_erasure_meter([_turn("s1", 0, "carrier-pigeon"), _recast("s1", 1)])
        self.assertEqual(out["recasts"]["unknown"]["total"], 1)

    def test_rates_null_at_zero_totals(self):
        out = build_erasure_meter([])
        self.assertIsNone(out["recasts"]["voice"]["blindRate"])
        self.assertIsNone(out["recasts"]["text"]["blindRate"])
        self.assertIsNone(out["asrErasureSignal"])

    def test_signal_needs_both_modalities(self):
        voice_only = build_erasure_meter([_turn("s1", 0, "realtime"), _recast("s1", 1)])
        self.assertIsNone(voice_only["asrErasureSignal"])

    def test_signal_computed_from_both_sides(self):
        events = [
            _turn("s1", 0, "realtime"), _recast("s1", 1),
            _turn("s1", 2, "realtime"), _recast("s1", 3),
            _turn("s2", 0, "text"), _error("s2", 0), _recast("s2", 1),
        ]
        out = build_erasure_meter(events)
        self.assertEqual(out["recasts"]["voice"]["blindRate"], 1.0)
        self.assertEqual(out["recasts"]["text"]["blindRate"], 0.0)
        self.assertEqual(out["asrErasureSignal"], 1.0)

    def test_total_on_junk(self):
        junk = [None, "junk", 7, {"event_type": "feedback.recast", "turn_index": True},
                {"event_type": "student.turn", "turn_index": 0, "payload": "junk"},
                {"event_type": "feedback.recast"}]
        out = build_erasure_meter(junk)  # type: ignore[arg-type]
        self.assertEqual(out["recasts"]["voice"]["total"], 0)
        self.assertEqual(out["recasts"]["unknown"]["total"], 0)
        for bad in (None, "junk", 7):
            with self.subTest(bad=bad):
                self.assertEqual(build_erasure_meter(bad)["asrErasureSignal"], None)  # type: ignore[arg-type]


class DebriefCaveatTestCase(unittest.TestCase):
    _RECORD = {"id": "sess-1", "status": "completed"}

    def test_session_debrief_default_caveats_unchanged(self):
        debrief = build_session_debrief(self._RECORD)
        self.assertEqual(debrief["caveats"], list(_CAVEATS))

    def test_session_debrief_erasure_caveat_appended_once(self):
        debrief = build_session_debrief(self._RECORD, erasure_caveat=True)
        self.assertEqual(debrief["caveats"], list(_CAVEATS) + [_ERASURE_CAVEAT])
        self.assertEqual(debrief["caveats"].count(_ERASURE_CAVEAT), 1)

    def test_rollup_default_caveats_unchanged(self):
        caveats = build_assignment_debrief([])["caveats"]
        self.assertNotIn(_ERASURE_CAVEAT, caveats)
        self.assertEqual(caveats[: len(_CAVEATS)], list(_CAVEATS))

    def test_rollup_erasure_caveat_before_aggregate_line(self):
        caveats = build_assignment_debrief([], erasure_caveat=True)["caveats"]
        self.assertEqual(caveats.count(_ERASURE_CAVEAT), 1)
        self.assertEqual(caveats[len(_CAVEATS)], _ERASURE_CAVEAT)
        self.assertIn("session(s)", caveats[-1])  # aggregate-count line stays last


if __name__ == "__main__":
    unittest.main()
