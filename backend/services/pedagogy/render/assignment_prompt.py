"""Render a :class:`PromptPlan` into the assignment system prompt.

This is the assignment system-prompt renderer — the unconditional path that
replaced the retired ``build_assignment_system_prompt`` builder. Two behaviours
worth calling out:

  1. the tutor stance is built with ``plan.targets`` so grammar slips route
     prompt-first (the target-type-aware feedback win); and
  2. on the voice surface the (most adherence-sensitive) TUTOR STANCE block is
     moved last — "critical-rules-last" for the realtime model, whose
     instruction adherence is fragile. Text keeps the original section order.

The section writers (spine / targets / guidance / task template) still
live in ``assignment_resolver`` and are imported here as pure functions; their
physical relocation into this package is a documented fast-follow. That import
is why ``render`` is NOT pulled into ``pedagogy/__init__`` eagerly (it would
chain to Canvas/compliance and taint the plan/routing import boundary); the
package exposes ``render_assignment_prompt`` lazily instead.
"""

from __future__ import annotations

from backend.services.assignment_resolver import (
    _build_assignment_spine,
    _build_assignment_targets,
    _build_teacher_guidance,
    _build_tutor_stance,
    build_task_template_prompt,
)
from backend.services.pedagogy.plan import PromptPlan
from backend.services.pedagogy.routing import recycling_directive_lines


def render_assignment_prompt(
    plan: PromptPlan,
    surface: str = "text",
    correction_light: bool = False,
    asr_posture: bool = False,
    scripted_tasks: bool = False,
) -> str:
    """Render ``plan`` to a system-prompt string for ``surface`` ("voice"/"text").

    ``asr_posture`` (young-learner D4) is off by default; when on AND
    ``surface == "voice"`` it appends the invariant-4 mishearing-tolerance line
    (plus the YL34 gated retry lines when ``plan.proficiency_gate.gated``) into
    the TUTOR STANCE block. Off, or on the text surface (typed input has no
    ASR), rendering is byte-identical.

    ``scripted_tasks`` (young-learner D3) is off by default; when off, a
    persisted ``scripted_practice`` row renders the default task template, so
    flipping the flag back off is a real rollback lever for the template, not
    just a creation gate.

    ``plan.session_shaped`` (young-learner D6) adds the three session-arc
    stance lines on both surfaces and swaps the default template's unbounded
    close rule for the bounded form; False renders byte-identically to today.
    """
    base_prompt = plan.base_prompt

    # Raw tutor mode: engine off, teacher's instructions pass through untouched.
    if plan.is_custom_prompt:
        return base_prompt

    assignment = plan.task_context.get("assignment", {})
    classroom = plan.task_context.get("classroom", {})
    mapping = plan.task_context.get("mapping", {})
    curriculum = plan.task_context.get("curriculum", {})
    pedagogy = plan.task_context.get("pedagogy", {})

    pre_stance: list[str] = [_build_assignment_spine(assignment, classroom)]
    targets = _build_assignment_targets(mapping, curriculum)
    if targets:
        pre_stance.append(targets)
    teacher_guidance = _build_teacher_guidance(mapping)
    if teacher_guidance:
        pre_stance.append(teacher_guidance)

    asr_lines: list[str] = []
    if asr_posture and surface == "voice":
        from backend.services.pedagogy.asr_posture import asr_stance_lines
        asr_lines = asr_stance_lines(
            bool(plan.proficiency_gate and plan.proficiency_gate.gated), surface
        )

    # D2 complexity cap: surface-independent (perspective coordination is not
    # an ASR phenomenon, so unlike the D4 lines these apply to text too). The
    # compiler already ANDed the flag with the cap key into plan.complexity_capped.
    posture_lines: list[str] = []
    if plan.complexity_capped:
        from backend.services.pedagogy.task_posture import task_posture_lines
        posture_lines = task_posture_lines()

    # D6 session shape: surface-independent like D2 (attention span is not an
    # ASR phenomenon; typed sessions drag too). The compiler already ANDed the
    # flag with the age-only shape key into plan.session_shaped.
    shape_lines: list[str] = []
    if plan.session_shaped:
        from backend.services.pedagogy.session_shape import session_shape_lines
        shape_lines = session_shape_lines()

    # The one behaviour win: target-type-aware correction routing.
    stance = _build_tutor_stance(
        plan.feedback_policy,
        plan.scaffold_policy,
        plan.output_policy,
        targets=plan.targets,
        correction_light=correction_light,
        affect=plan.affect,
        proficiency_gate=plan.proficiency_gate,
        asr_stance_lines=asr_lines,
        task_posture_lines=posture_lines,
        session_shape_lines=shape_lines,
        complexity_capped=plan.complexity_capped,
    )

    # D3 selective passthrough: the real task type is threaded through ONLY for
    # scripted_practice, and only while its flag is on (the docstring's
    # rollback note); the four legacy types keep the dead task_type="" quirk so
    # every existing prompt stays byte-identical (see docs/superpowers/specs/
    # 2026-07-05-pedagogy-yl-asr-posture-scripted-family-design.md).
    task_directive = build_task_template_prompt(
        task_type=plan.task_type if (scripted_tasks and plan.task_type == "scripted_practice") else "",
        assignment=assignment,
        curriculum=curriculum,
        pedagogy=pedagogy,
        mapping=mapping,
        # D6: swaps the default rule's unbounded close phase for the bounded
        # form when the learner is session-shaped (no-op for named rules).
        session_shaped=plan.session_shaped,
    ).strip()

    recycling_block = ""
    coverage_state = plan.coverage_state
    if coverage_state is not None and not coverage_state.is_empty():
        feedback_mode = (plan.feedback_policy or {}).get("mode", "balanced")
        lines = recycling_directive_lines(coverage_state, feedback_mode=feedback_mode, surface=surface)
        if lines:
            body = "".join(f"- {line}\n" for line in lines)
            recycling_block = f"RECYCLING (prior sessions)\n{body}".strip()

    post_stance: list[str] = [task_directive] if task_directive else []
    if recycling_block:
        post_stance.append(recycling_block)

    if surface == "voice":
        # Critical-rules-last: stance after the task template for the voice model.
        sections = [*pre_stance, *post_stance, stance]
    else:
        # Legacy order: stance immediately after teacher guidance.
        sections = [*pre_stance, stance, *post_stance]

    overlay = "\n\n".join(section for section in sections if section.strip())
    if not base_prompt:
        return overlay
    return f"{base_prompt}\n\n{overlay}".strip()
