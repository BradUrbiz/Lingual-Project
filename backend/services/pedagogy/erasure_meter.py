"""ASR-erasure proxy meter (young-learner D5, pure).

Import boundary (invariant 7a): stdlib only. Counts only, never content — the
output carries no transcript text.

Why this exists: the live voice STT (``gpt-realtime-whisper``) is an LM-smoothed
model class measured to silently erase 44-57% of true young-learner errors from
transcripts (research finding YL29), so every transcript consumer (ERROR_RULES
detection, chips, analytics, debrief) is blind to erased errors. But every voice
turn has TWO listeners: the realtime tutor hears the raw AUDIO natively, and its
reply is model-generated exact text — so a ``feedback.recast`` (regex-detected on
the tutor's reply) is ASR-free evidence the tutor heard something to fix. A
recast whose corrected student turn shows NO transcript-side error detection is a
"blind recast": the pipeline never saw what the tutor corrected. Computing the
blind-recast rate separately for voice and text turns gives a built-in control —
text has no ASR, so its blind rate is pure detection-heuristic narrowness, and
``voice.blindRate - text.blindRate`` isolates the ASR-erasure component.

Provenance trap this module must dodge: the analytics pipeline ALSO emits
``metric.error_detected`` events inferred FROM the tutor's feedback behavior
(``_infer_feedback_errors``), at the ASSISTANT's turn index — counting those as
"the pipeline saw it" would make every recast self-sighting. Student and
assistant turns share one monotonic per-session index, so sightedness is keyed to
error events at the attributed STUDENT index only.

Derived from already-persisted ``learning_events``; the DB read happens in the
route layer (same posture as ``voice_fidelity.py``). Spec:
docs/superpowers/specs/2026-07-05-pedagogy-yl-erasure-honesty-design.md.
"""

from __future__ import annotations

from typing import Any

_RECAST = "feedback.recast"
_STUDENT_TURN = "student.turn"
_ERROR_TYPES = ("metric.error_detected", "metric.repeated_error")
_VOICE_SOURCE = "realtime"
_TEXT_SOURCE = "text"


def build_erasure_meter(events: list[dict], *, window: int = 2) -> dict[str, Any]:
    """Blind-recast rate per modality from persisted events. Pure, total, no-raise.

    For each ``feedback.recast`` at assistant index A: attribute it to the
    nearest preceding ``student.turn`` S in ``[A-window, A-1]`` (same session);
    no such turn puts the recast in the ``unknown`` bucket. Modality comes from
    that student turn's ``payload.source``. The recast is SIGHTED if a
    transcript-side error event exists at S; error events at A itself are
    inferred FROM the feedback (circular) and never count.
    """
    student_by_session: dict[Any, dict[int, str]] = {}
    errors_by_session: dict[Any, set[int]] = {}
    recasts: list[tuple[Any, int]] = []

    for event in events if isinstance(events, list) else []:
        if not isinstance(event, dict):
            continue
        turn_index = event.get("turn_index")
        if isinstance(turn_index, bool) or not isinstance(turn_index, int):
            continue
        event_type = event.get("event_type")
        session_id = event.get("session_id")
        if session_id is not None and not isinstance(session_id, str):
            continue  # totality: session_id is str|None in production; junk must not raise
        payload = event.get("payload")
        if not isinstance(payload, dict):
            payload = {}
        if event_type == _STUDENT_TURN:
            source = payload.get("source")
            student_by_session.setdefault(session_id, {})[turn_index] = (
                source if isinstance(source, str) else ""
            )
        elif event_type in _ERROR_TYPES:
            errors_by_session.setdefault(session_id, set()).add(turn_index)
        elif event_type == _RECAST:
            recasts.append((session_id, turn_index))

    buckets: dict[str, dict[str, int]] = {
        "voice": {"total": 0, "blind": 0},
        "text": {"total": 0, "blind": 0},
        "unknown": {"total": 0},
    }
    for session_id, recast_turn in recasts:
        students = student_by_session.get(session_id, {})
        attributed = None
        for turn in range(recast_turn - 1, recast_turn - window - 1, -1):
            if turn in students:
                attributed = turn
                break
        if attributed is None:
            buckets["unknown"]["total"] += 1
            continue
        source = students[attributed]
        bucket = (
            "voice" if source == _VOICE_SOURCE
            else "text" if source == _TEXT_SOURCE
            else "unknown"
        )
        buckets[bucket]["total"] += 1
        if bucket == "unknown":
            continue
        if attributed not in errors_by_session.get(session_id, set()):
            buckets[bucket]["blind"] += 1

    def _rate(bucket: dict[str, int]) -> float | None:
        return round(bucket["blind"] / bucket["total"], 4) if bucket["total"] else None

    voice_rate = _rate(buckets["voice"])
    text_rate = _rate(buckets["text"])
    signal = (
        round(voice_rate - text_rate, 4)
        if voice_rate is not None and text_rate is not None
        else None
    )
    return {
        "window": window,
        "recasts": {
            "voice": {**buckets["voice"], "blindRate": voice_rate},
            "text": {**buckets["text"], "blindRate": text_rate},
            "unknown": {"total": buckets["unknown"]["total"]},
        },
        "asrErasureSignal": signal,
    }
