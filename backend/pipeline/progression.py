"""Progression controller foundation (Phase F).

This module does not replace the existing Learn Path or Study Next. It provides
the total action selector and Mastery Frontier primitives that later wiring can
call from lesson generation and Home snapshots.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from database import get_due_words, list_concept_mastery_rows, unresolved_mistakes
from pipeline import ability, difficulty, need


@dataclass
class ProgressionAction:
    kind: str
    concept_tag: str = ""
    dimension: str = ""
    node_key: str = ""
    target_difficulty: float = 0.0
    reason: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "kind": self.kind,
            "concept_tag": self.concept_tag,
            "dimension": self.dimension,
            "node_key": self.node_key,
            "target_difficulty": self.target_difficulty,
            "reason": self.reason,
        }


def mastery_frontier() -> dict:
    """Scalar mastery summary over known per-dimension mastery rows."""
    rows = list_concept_mastery_rows()

    if not rows:
        return {"frontier": 0.0, "items": 0, "production_ready": 0}

    total = 0.0
    production_ready = 0
    for r in rows:
        stability_score = min(1.0, float(r["stability"] or 0.0) / 5.0)
        total += stability_score
        if int(r["production_attempts"] or 0) > 0:
            production_ready += 1
    return {
        "frontier": round(total / len(rows), 4),
        "items": len(rows),
        "production_ready": production_ready,
    }


def _current_node() -> dict:
    try:
        from pipeline import learn_path
        state = learn_path.path_state()
    except Exception:
        return {}
    for unit in state.get("units") or []:
        for node in unit.get("nodes") or []:
            if node.get("status") == "current" or node.get("attempted"):
                return node
    return {}


def _repair_action() -> ProgressionAction | None:
    rows = unresolved_mistakes(limit=1)
    if not rows:
        return None
    r = rows[0]
    dim = str(r.get("dimension") or "")
    return ProgressionAction(
        kind="blocking_repair",
        concept_tag=str(r.get("concept_tag") or ""),
        dimension=dim,
        target_difficulty=difficulty.slot_target(ability.estimate(str(r.get("concept_tag") or ""), dim).theta, "warmup"),
        reason={
            "primary": "Repair an unresolved mistake.",
            "evidence": {
                "mistake_id": r.get("id"),
                "error_type": r.get("error_type"),
                "severity": r.get("severity"),
            },
        },
    )


def _due_action() -> ProgressionAction | None:
    due = get_due_words()
    if not due:
        return None
    row = sorted(due, key=lambda x: float(x.get("stability") or 0.0))[0]
    concept = str(row.get("concept_tag") or f"vocabulary.{row.get('greek') or row.get('word') or 'review'}")
    dim = str(row.get("dimension") or "vocabulary")
    est = ability.estimate(concept, dim)
    return ProgressionAction(
        kind="fsrs_due",
        concept_tag=concept,
        dimension=dim,
        target_difficulty=est.target_warmup,
        reason={
            "primary": "Review due material before it decays further.",
            "evidence": {"stability": row.get("stability"), "next_review": row.get("next_review")},
        },
    )


def _need_action() -> ProgressionAction | None:
    top = need.top_need()
    if not top:
        return None
    concept = top.get("concept_tag") or ""
    dim = top.get("dimension") or ""
    est = ability.estimate(concept, dim)
    return ProgressionAction(
        kind="target_weak",
        concept_tag=concept,
        dimension=dim,
        target_difficulty=est.target_core,
        reason=top.get("reason") or {},
    )


def _new_node_action() -> ProgressionAction | None:
    node = _current_node()
    if not node:
        return None
    concept = f"learn.{node.get('key')}"
    dim = str(node.get("kind") or "lesson")
    return ProgressionAction(
        kind="new_node",
        concept_tag=concept,
        dimension=dim,
        node_key=str(node.get("key") or ""),
        target_difficulty=difficulty.slot_target(0.0, "core"),
        reason={
            "primary": "Continue the current Learn Path node.",
            "evidence": {"caption": node.get("caption"), "status": node.get("status")},
        },
    )


def _stretch_action() -> ProgressionAction:
    top = need.top_need()
    concept = top.get("concept_tag") or "general.stretch"
    dim = top.get("dimension") or "speaking"
    est = ability.estimate(concept, dim)
    return ProgressionAction(
        kind="stretch",
        concept_tag=concept,
        dimension=dim,
        target_difficulty=est.target_stretch,
        reason={"primary": "Generate a fresh stretch item.", "evidence": {"fallback": True}},
    )


def next_action() -> dict:
    """Total liveness selector: repair -> due -> weak -> new -> stretch."""
    for chooser in (_repair_action, _due_action, _need_action, _new_node_action):
        action = chooser()
        if action is not None:
            return action.as_dict()
    return _stretch_action().as_dict()


def lesson_slots(size: int = 10, action: dict | None = None) -> list[dict]:
    """Return a stable slot skeleton for later lesson generation wiring."""
    action = action or next_action()
    slots = []
    if size >= 2:
        slots.extend([{"slot": "warmup"}, {"slot": "review"}])
    core_count = max(1, size - len(slots) - 2)
    slots.extend({"slot": "core", "action": action} for _ in range(core_count))
    slots.append({"slot": "assessment", "action": action})
    slots.append({"slot": "stretch", "action": action})
    return slots[: max(1, size)]
