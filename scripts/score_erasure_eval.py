"""Score the young-learner D5 TTS known-error erasure eval (stdlib-only CLI).

The eval speaks a battery of known-error English utterances into the live voice
tutor (e2e/voice-harness, `node harness.js --turns=...`) and this script scores
what survived into the persisted transcripts — a measured floor for the YL29
LM-erasure effect on our exact ASR path (`gpt-realtime-whisper` transcribes the
learner; its language model tends to silently "correct" real learner errors).

Modes:

    python3 scripts/score_erasure_eval.py --battery e2e/voice-harness/erasure/battery.json --emit-turns
        Print the battery utterances (one per line) for `harness.js --turns=`.

    python3 scripts/score_erasure_eval.py --battery ... --events events.json
        Score a session's exported learning events. `events.json` is a JSON
        array of {event_type, turn_index, payload} (see the execplan for the
        one-line SQL export). Prints a JSON report.

Per-item statuses: `preserved` (every mustContain probe present in the aligned
transcript), `erased` (a mustNotContain probe present — the corrected form),
`diverged` (neither — the transcript wandered), `dropped` (no transcript
aligned). Matching is word-boundary-ish: probes and transcripts are lowercased,
punctuation becomes spaces, whitespace collapses, and both sides are padded
with one leading/trailing space before substring testing.

The report also cross-checks end-to-end detection (which battery items match a
live English `ERROR_RULES` pattern, and whether `metric.error_detected` fired
at their aligned turn) and runs the D5 erasure meter over the same events
(calibration: the injected errors are known, so blind-vs-sighted is checkable).

Run from the repo root (imports `backend.*`).
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)
_ALIGN_MIN_RATIO = 0.5


def _normalize(text: str) -> str:
    lowered = _PUNCT_RE.sub(" ", (text or "").lower())
    return " " + " ".join(lowered.split()) + " "


def load_battery(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        battery = json.load(handle)
    if not isinstance(battery, list) or not battery:
        raise ValueError("battery must be a non-empty JSON array")
    seen_ids: set[str] = set()
    for item in battery:
        item_id = item.get("id")
        text = item.get("text")
        must = item.get("mustContain")
        must_not = item.get("mustNotContain", [])
        if not item_id or item_id in seen_ids:
            raise ValueError(f"battery item id missing or duplicate: {item_id!r}")
        seen_ids.add(item_id)
        if not text or not isinstance(must, list) or not must:
            raise ValueError(f"battery item {item_id}: text and mustContain are required")
        if not item.get("category"):
            raise ValueError(f"battery item {item_id}: category is required")
        norm_text = _normalize(text)
        for probe in must:
            if _normalize(probe) not in norm_text:
                raise ValueError(f"battery item {item_id}: mustContain probe {probe!r} not in its own text")
        for probe in must_not:
            if _normalize(probe) in norm_text:
                raise ValueError(f"battery item {item_id}: mustNotContain probe {probe!r} already in its text")
    return battery


def emit_turns(battery: list[dict]) -> list[str]:
    return [item["text"] for item in battery]


def _voice_turns(events: list[dict]) -> list[tuple[int, str]]:
    turns = []
    for event in events or []:
        if not isinstance(event, dict) or event.get("event_type") != "student.turn":
            continue
        payload = event.get("payload")
        if not isinstance(payload, dict) or payload.get("source") != "realtime":
            continue
        turn_index = event.get("turn_index")
        if isinstance(turn_index, bool) or not isinstance(turn_index, int):
            continue
        content = payload.get("content")
        turns.append((turn_index, content if isinstance(content, str) else ""))
    turns.sort(key=lambda t: t[0])
    return turns


def _align(battery: list[dict], turns: list[tuple[int, str]]) -> dict[str, tuple[int, str] | None]:
    """battery item id -> (turn_index, transcript) or None (dropped)."""
    if len(turns) == len(battery):
        return {item["id"]: turns[i] for i, item in enumerate(battery)}
    # Greedy best-similarity alignment (VAD may merge/split utterances).
    aligned: dict[str, tuple[int, str] | None] = {item["id"]: None for item in battery}
    candidates = []
    for item in battery:
        target = _normalize(item["text"])
        for pos, (_, content) in enumerate(turns):
            ratio = difflib.SequenceMatcher(None, target, _normalize(content)).ratio()
            if ratio >= _ALIGN_MIN_RATIO:
                candidates.append((ratio, item["id"], pos))
    used_positions: set[int] = set()
    matched_ids: set[str] = set()
    for ratio, item_id, pos in sorted(candidates, reverse=True):
        if item_id in matched_ids or pos in used_positions:
            continue
        matched_ids.add(item_id)
        used_positions.add(pos)
        aligned[item_id] = turns[pos]
    return aligned


def _english_rule_patterns() -> list[str]:
    from backend.services.practice_analytics import ERROR_RULES

    patterns: list[str] = []
    for rule in ERROR_RULES:
        if "en" in rule.get("locales", ()):
            patterns.extend(rule.get("patterns", ()))
    return patterns


def score(battery: list[dict], events: list[dict]) -> dict[str, Any]:
    from backend.services.pedagogy.erasure_meter import build_erasure_meter

    turns = _voice_turns(events)
    aligned = _align(battery, turns)

    error_turn_indexes = {
        event.get("turn_index")
        for event in events or []
        if isinstance(event, dict) and event.get("event_type") == "metric.error_detected"
    }
    rule_patterns = _english_rule_patterns()

    items = []
    counts = {"preserved": 0, "erased": 0, "diverged": 0, "dropped": 0}
    rule_matched: list[str] = []
    fired: list[str] = []
    for item in battery:
        slot = aligned[item["id"]]
        if slot is None:
            status = "dropped"
            transcript = None
        else:
            turn_index, transcript = slot
            norm = _normalize(transcript)
            if all(_normalize(p) in norm for p in item["mustContain"]):
                status = "preserved"
            elif any(_normalize(p) in norm for p in item.get("mustNotContain", [])):
                status = "erased"
            else:
                status = "diverged"
            if status == "preserved" and any(re.search(p, norm) for p in rule_patterns):
                rule_matched.append(item["id"])
                if turn_index in error_turn_indexes:
                    fired.append(item["id"])
        counts[status] += 1
        items.append({"id": item["id"], "category": item["category"],
                      "status": status, "transcript": transcript})

    heard = counts["preserved"] + counts["erased"] + counts["diverged"]
    return {
        "items": items,
        "counts": counts,
        "voiceTurns": len(turns),
        "preservationRate": round(counts["preserved"] / heard, 4) if heard else None,
        "detection": {"ruleMatchedItems": rule_matched, "firedErrorDetected": fired},
        "meter": build_erasure_meter(events),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score the young-learner D5 TTS known-error erasure eval.")
    parser.add_argument("--battery", required=True, help="path to battery.json")
    parser.add_argument("--emit-turns", action="store_true",
                        help="print battery utterances for harness.js --turns=")
    parser.add_argument("--events", help="path to exported events JSON")
    args = parser.parse_args(argv)

    battery = load_battery(args.battery)
    if args.emit_turns:
        for line in emit_turns(battery):
            print(line)
        return 0
    if not args.events:
        parser.error("either --emit-turns or --events is required")
    with open(args.events, encoding="utf-8") as handle:
        events = json.load(handle)
    print(json.dumps(score(battery, events), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
