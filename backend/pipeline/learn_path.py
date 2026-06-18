"""Canonical Learn Path graph + authoritative unlock state.

The path skeleton (units, node kinds, captions, ordering) and the unlock rule now
live on the backend — one durable graph instead of UI conditionals. The frontend
renders whatever this returns. A node is:

  completed → passed its mastery gate; unlocks the next node
  current   → the next gate to clear (all earlier nodes completed)
  attempted → evidence recorded but not yet passed (blocks progression, replayable)
  locked    → an earlier node isn't complete, or its unit is locked

Mirrors the A1 Learn Path Seed. `attempted` is what makes the gate visible: a
failed node keeps the rest of the path locked until it's passed.
"""
from __future__ import annotations

from database import list_learn_nodes
from pipeline.curated_lessons import PATH_UNITS

UNITS = PATH_UNITS


def path_state(progress: dict | None = None) -> dict:
    """Compute the full path with authoritative per-node status from stored
    learn-node rows ({node_key: {status, score}})."""
    progress = progress if progress is not None else (list_learn_nodes() or {})
    units_out = []
    prev_all_done = True

    for u in UNITS:
        locked_unit = bool(u.get("locked"))
        nodes_out = []
        for i, n in enumerate(u["nodes"]):
            key = f"{u['id']}-{i}"
            stored = progress.get(key) or {}
            stored_status = stored.get("status")
            done = stored_status == "completed"

            if locked_unit:
                status = "locked"
            elif done:
                status = "completed"
            elif prev_all_done:
                status = "current"
            else:
                status = "locked"

            nodes_out.append({
                "key": key,
                "unit_id": u["id"],
                "level": u.get("level") or u["id"].split("-")[0],
                "kind": n["kind"],
                "caption": n["caption"],
                "status": status,
                "attempted": stored_status == "attempted",
                "score": float(stored.get("score") or 0),
                "near_checkpoint": (i + 1 < len(u["nodes"])) and u["nodes"][i + 1]["kind"] == "checkpoint",
            })
            prev_all_done = prev_all_done and done and not locked_unit

        units_out.append({
            "id": u["id"],
            "level": u.get("level") or u["id"].split("-")[0],
            "title": u["title"],
            "eyebrow": u["eyebrow"],
            "tone": u.get("tone", "aegean"),
            "locked": locked_unit,
            "nodes": nodes_out,
        })

    total = sum(len(u["nodes"]) for u in UNITS if not u.get("locked"))
    completed = sum(1 for uu in units_out for nn in uu["nodes"] if nn["status"] == "completed")
    active_level = "A1"
    for unit in units_out:
        for node in unit["nodes"]:
            if node["status"] == "current" or node.get("attempted"):
                active_level = node.get("level") or active_level
                break
        else:
            continue
        break
    return {
        "level": active_level,
        "scope": "A1→A2",
        "units": units_out,
        "total": total,
        "completed": completed,
        "percent": round(completed / total * 100) if total else 0,
    }
