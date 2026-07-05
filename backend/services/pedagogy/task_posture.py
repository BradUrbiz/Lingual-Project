"""Task-complexity cap + 8-10 turbulence fallback (young-learner delta D2).

Evidence (``docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md``):
YL19 — real-time perspective-tracking is still non-adult at the top of 10-13,
so conversation-task coordination demands must stay below the secondary (13+)
baseline for young learners *regardless of assessed proficiency*. YL20/YL21 —
8-10 is a high-variance collaboration zone and negotiation is reactive
(repair-after-breakdown) below the 9/10 hinge, so when a young learner
falters the tutor absorbs coordination load (scaffold fallback) instead of
switching task shape. YL25 — the 1:1 dyadic format is the favorable one and
is already the product's shape.

The cap key deliberately differs from the D1 proficiency gate: feedback
DIRECTION is proficiency-gated (YL12 → ``proficiency_gate.py``), task
COMPLEXITY is age-gated (YL19) — an assessed-Intermediate 11-year-old is
capped here while staying ungated for D1. The key reads the ``age_years``
evidence the gate object carries from the same single profile read (zero
extra reads on the prompt path).

Pure + stdlib-only (invariant 7a): no DB/OpenAI/Canvas imports. Threaded by
``resolve_assignment_system_prompt`` → ``compile_prompt_plan``
(``PromptPlan.complexity_capped``) behind ``PEDAGOGY_ENGINE_COMPLEXITY_CAP``.
Spec: ``docs/superpowers/specs/2026-07-05-pedagogy-yl-complexity-cap-design.md``.
"""

from __future__ import annotations

from typing import Any

from backend.services.pedagogy.proficiency_gate import AGE_PROXY_MAX_AGE

_COORDINATION_CAP_LINES = (
    "Run the task one step at a time: ask one question or set up one decision per "
    "turn; never stack multi-part comparisons or ask the learner to weigh several "
    "factors at once.",
    "You own the task state: keep track of who knows what, what is settled, and "
    "what comes next, and restate it in one simple line whenever it changes — "
    "never rely on the learner to track your hidden information or remember "
    "earlier state.",
)

_TURBULENCE_FALLBACK_LINES = (
    "If the learner stalls or gives minimal answers twice in a row, absorb the "
    "coordination load: restate where you both are in one simple line, take the "
    "next task step yourself, and hand back one smaller piece — a single choice "
    "or one short question.",
    "Check understanding before building on a step instead of repairing after a "
    "breakdown; prevention is your job here, not the learner's.",
)


def complexity_capped(gate: Any) -> bool:
    """Total predicate: capped when D1-gated OR profile age is young (<=12).

    ``gate`` is a ``ProficiencyGate`` (or ``None``/junk — never raises). The
    age arm is what makes D2 more than a D1 reuse: YL19 is an age finding, so
    an assessed non-novice child still gets the cap.
    """
    if gate is None:
        return False
    if bool(getattr(gate, "gated", False)):
        return True
    age = getattr(gate, "age_years", None)
    if isinstance(age, bool) or not isinstance(age, int):
        return False
    return 0 < age <= AGE_PROXY_MAX_AGE


def task_posture_lines() -> list[str]:
    """The four TUTOR STANCE lines for a capped learner (both surfaces).

    Coordination-cap pair (YL19) first, turbulence-fallback pair (YL20/YL21)
    second. Surface-independent — perspective coordination is not an ASR
    phenomenon, so unlike the D4 lines these apply to text as well as voice.
    """
    return [*_COORDINATION_CAP_LINES, *_TURBULENCE_FALLBACK_LINES]


def cap_follow_up_pressure(pressure: str) -> str:
    """Cap the output-pressure form at "balanced" for capped learners.

    The ``"high"`` stance phrasing ("actively press for elaboration,
    comparison, and justification") is itself the YL19 perspective-coordination
    demand, so the cap replaces only that FORM — the tutor still presses for
    one more detail (bounded nudge, D1 decision-2 precedent). Everything other
    than ``"high"`` passes through unchanged.
    """
    return "balanced" if pressure == "high" else pressure
