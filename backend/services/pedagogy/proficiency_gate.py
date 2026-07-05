"""Proficiency-gated feedback direction (young-learner delta D1).

Evidence (``docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md``):
YL12 — for low-proficiency, low-input EFL learners the prompts>recasts
direction *inverts*: recasts beat explicit correction on both accuracy and
willingness-to-communicate. YL13 — explicit metalinguistic reflection is
unreliable before ~5 and consolidates through ~7. YL15 — by Korean grades 4-6
L1 metalinguistic awareness transfers into L2, so the gate must lift as
proficiency grows. Design rule (PEDAGOGY_ENGINE.md §7): proficiency is the
primary branch, age the secondary — absent an assessment, a young profile age
is a conservative novice proxy; adults without an assessment stay ungated.

When the gate is on (``gated=True``) the engine biases the correction FORM:
every target routes recast-first (including rule-based grammar) and the
escalation step models the correct form instead of prompting metalinguistic
self-repair. It never silences teacher-requested correction (bounded nudge,
same posture as the S4.1 affect override).

Pure + stdlib-only (invariant 7a): no DB/OpenAI/Canvas imports. The impure
reader is ``practice_analytics.compute_student_proficiency_gate`` (flag-gated
outside its try, fail-open to ``None`` = ungated).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Novice Low/Mid/High on the 0-10 ACTFL stage scale (scoring.ACTFL_LEVEL_DESCRIPTIONS).
NOVICE_MAX_STAGE = 2
# Legacy 5-band results: stages 0-1 of 5 read as novice.
NOVICE_MAX_STAGE_LEGACY_5 = 1
# Absent assessment results, a profile age at/below this gates conservatively.
AGE_PROXY_MAX_AGE = 12


@dataclass(frozen=True)
class ProficiencyGate:
    """Whether feedback should route recast-first below the proficiency floor."""

    gated: bool
    tier: str  # "novice" | "established" | "unknown"
    source: str  # "assessment" | "age_proxy" | "none"
    # Carried evidence for the D2 complexity-cap key (task_posture.py): task
    # complexity is age-gated (YL19) even when feedback direction is not, so
    # the profile age rides every branch. compare=False on purpose — equality
    # means "same verdict" (gated/tier/source), not "same evidence".
    age_years: int | None = field(default=None, compare=False)


UNGATED = ProficiencyGate(gated=False, tier="unknown", source="none")


def _as_int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def compute_proficiency_gate(profile_context: Any) -> ProficiencyGate:
    """Total function: any malformed input degrades to :data:`UNGATED`.

    Precedence: assessment level string > assessment stage (scale-aware) >
    age proxy > ungated. The level string is preferred because it is
    band-scale-independent.
    """
    profile = profile_context if isinstance(profile_context, dict) else {}
    results = profile.get("results")
    results = results if isinstance(results, dict) else {}

    # Parsed once up front and carried on every branch (D2 evidence field);
    # non-positive ages are noise, not evidence.
    age = _as_int(profile.get("age"))
    if age is not None and age <= 0:
        age = None

    if results:
        level = results.get("proficiency_level") or results.get("actfl_level")
        if isinstance(level, str) and level.strip():
            if level.strip().lower().startswith("novice"):
                return ProficiencyGate(
                    gated=True, tier="novice", source="assessment", age_years=age
                )
            return ProficiencyGate(
                gated=False, tier="established", source="assessment", age_years=age
            )

        stage = _as_int(results.get("global_stage"))
        if stage is not None:
            band_scale = _as_int(results.get("band_scale"))
            if band_scale is None:
                # Mirror get_user_proficiency_context's legacy-scale inference.
                domain_bands = results.get("domain_bands")
                bands = (
                    [b for b in (_as_int(v) for v in domain_bands.values()) if b is not None]
                    if isinstance(domain_bands, dict)
                    else []
                )
                max_band = max(bands, default=0)
                band_scale = 5 if max_band <= 5 and stage <= 5 else 10
            ceiling = NOVICE_MAX_STAGE_LEGACY_5 if band_scale <= 5 else NOVICE_MAX_STAGE
            if stage <= ceiling:
                return ProficiencyGate(
                    gated=True, tier="novice", source="assessment", age_years=age
                )
            return ProficiencyGate(
                gated=False, tier="established", source="assessment", age_years=age
            )

    if age is not None and age <= AGE_PROXY_MAX_AGE:
        return ProficiencyGate(gated=True, tier="novice", source="age_proxy", age_years=age)

    if age is not None:
        # Over-age, no assessment: same UNGATED verdict (compare=False keeps
        # equality), but the age evidence still rides for D2's key.
        return ProficiencyGate(gated=False, tier="unknown", source="none", age_years=age)
    return UNGATED


def serialize_proficiency_gate(gate: ProficiencyGate) -> dict[str, Any]:
    return {"gated": bool(gate.gated), "tier": gate.tier, "source": gate.source}
