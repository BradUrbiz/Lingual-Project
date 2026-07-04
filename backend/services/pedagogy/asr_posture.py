"""Child ASR posture stance lines (young-learner delta D4).

Evidence (``docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md``):
YL27/YL28/YL30/YL31 — child speech recognition is unreliable and *context*-
conditioned (WER is age-graded up to ~7-fold, and scripted-read speech is
~7-8x more reliable than spontaneous speech). YL34 — after a misrecognition,
children hyperarticulate and raise pitch, so an identically repeated retry
prompt degrades rather than helps. The engine document declares invariant 4
("a mishearing must never be scored as a learner error") but no line of the
live tutor prompt implemented it before this module — it existed only in the
S3.1 coach-review prompt (``coach_review.py``).

Pure + stdlib-only (invariant 7a): no DB/OpenAI/Canvas imports. Threaded into
the render path by ``resolve_assignment_system_prompt`` /
``render_assignment_prompt`` (``pedagogy/integration.py``,
``pedagogy/render/assignment_prompt.py``), which key the gated lines off the
already-threaded ``plan.proficiency_gate`` — zero extra reads on the prompt
path.
"""

from __future__ import annotations


def asr_stance_lines(proficiency_gated: bool, surface: str) -> list[str]:
    """Voice-only ASR posture lines for the TUTOR STANCE block.

    Returns ``[]`` for any surface other than ``"voice"`` — typed input has no
    ASR, so text prompts are untouched by this whole slice. The baseline line
    (invariant 4) applies to every voice learner; the two gated lines (YL34
    no-identical-reprompt + downshift-then-move-on) apply only when
    ``proficiency_gated`` is True.
    """
    if surface != "voice":
        return []

    lines = [
        "If you are not confident you heard the learner correctly, briefly confirm "
        "what they meant instead of correcting; never treat a possible mishearing as "
        "a learner error.",
    ]
    if proficiency_gated:
        lines.append(
            "When you ask the learner to try again after an unclear or missed attempt, "
            "never repeat your question or model sentence word-for-word: rephrase it "
            "more simply, offer a two-option choice, or model the target once more, "
            "slowly."
        )
        lines.append(
            "If a second attempt still misses, accept it and move on; return to the "
            "target later instead of drilling the same line."
        )
    return lines
