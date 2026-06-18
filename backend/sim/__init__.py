"""GreekΦωνή adaptive-progression simulation harness.

A self-contained, dependency-light simulator used to *prototype and tune* the
Adaptive Progression Engine **before** any of it is wired into the live app.

It models:
  - a synthetic A1→B1 curriculum graph (`curriculum`),
  - synthetic learners with latent mastery, FSRS-like forgetting, and
    desirable-difficulty learning (`learner`),
  - selection policies — baselines now, the real controller logic later
    (`policy`),
  - and the metrics that turn the four guarantees (G1–G4) into numbers
    (`metrics`).

Nothing here imports the FastAPI app or touches the SQLite database, so running
or tuning the simulator can never affect a real learner's data.
"""

from __future__ import annotations

__all__ = ["curriculum", "learner", "policy", "metrics", "runner"]
