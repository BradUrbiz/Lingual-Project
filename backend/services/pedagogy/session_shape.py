"""Session shape as a band parameter (young-learner delta D6).

Evidence (``docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md``):
YL50 — sustained attention in a real grade-1 classroom ran ~7 minutes, while a
structured, engaging 1:1 setting supports ~15 minutes without decline from age
~3.5; our 1:1 format sits on the favorable side, so ~15 minutes (about 12-16
learner turns at voice cadence) is the honest arc anchor — stated as a
heuristic, checkable later against ``student_turn_count`` telemetry. YL45 —
10-year-olds repeating the same task shape with fresh content gained pace,
words, accuracy, and confidence (LOW strength), so within-session variation
beats scene novelty.

The shape key is AGE-ONLY — deliberately narrower than D2's cap key. YL50/YL45
are attention/development findings with no proficiency arm: there is no
evidence for shortening an assessed-novice ADULT's sessions. ``age_years``
rides the ``ProficiencyGate`` object from the same single profile read (zero
extra reads on the prompt path).

Pure + stdlib-only (invariant 7a): no DB/OpenAI/Canvas imports. Threaded by
``resolve_assignment_system_prompt`` → ``compile_prompt_plan``
(``PromptPlan.session_shaped``) behind ``PEDAGOGY_ENGINE_SESSION_SHAPE``.
Spec: ``docs/superpowers/specs/2026-07-05-pedagogy-yl-session-shape-design.md``.
"""

from __future__ import annotations

from typing import Any

from backend.services.pedagogy.proficiency_gate import AGE_PROXY_MAX_AGE

_ARC_LINES = (
    "Keep the pace light and the segments short: one scene and one small goal at "
    "a time; complete each small exchange rather than stretching it with extra "
    "follow-ups.",
    "After about 12-16 learner turns, steer the conversation toward a natural "
    "close instead of opening new scenes; end warmly on something the learner "
    "did well.",
    "When the learner needs more practice, re-run the same task shape with small "
    "variations - new details, same pattern - instead of inventing a new scenario.",
)

# Form-swap strings for the DEFAULT task template rule (the only unbounded rule
# that can render on the live path). They replace the "Close only after the
# learner has clearly demonstrated..." phase and its completion gate, which for
# a struggling child are instructions to overrun attention span (YL50).
BOUNDED_CLOSE_PHASE = (
    "Close when the learner has demonstrated the assignment success criteria, or "
    "when the session has run its natural arc; wind down warmly and finish on "
    "something the learner did well, even if the criteria are only partly met."
)

BOUNDED_COMPLETION = (
    "Do not stretch the session to force completion; when the arc is spent, a "
    "warm close with partial progress beats a long session that overruns the "
    "learner's attention."
)


def session_shaped(gate: Any) -> bool:
    """Total predicate: shaped ONLY on child age (1..``AGE_PROXY_MAX_AGE``).

    ``gate`` is a ``ProficiencyGate`` (or ``None``/junk — never raises). Unlike
    D2's ``complexity_capped`` there is no ``gated`` arm: an assessed-novice
    adult is NOT shaped (the attention evidence has no proficiency dimension).
    """
    if gate is None:
        return False
    age = getattr(gate, "age_years", None)
    if isinstance(age, bool) or not isinstance(age, int):
        return False
    return 0 < age <= AGE_PROXY_MAX_AGE


def session_shape_lines() -> list[str]:
    """The three TUTOR STANCE arc lines for a shaped learner (both surfaces).

    Short-segment pacing, the bounded 12-16-turn arc, and repetition-over-
    novelty. Surface-independent — attention span is not an ASR phenomenon,
    and typed sessions drag too (same posture as the D2 lines).
    """
    return list(_ARC_LINES)
