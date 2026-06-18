"""CLI entry point for the simulation harness."""

from __future__ import annotations
import argparse
import statistics
import json
import sys
import concurrent.futures

from sim.learner import PROFILES
from sim.policy import FixedPolicy, RandomPolicy
from sim.policy_reference import ReferencePolicy
from sim.policy_momentum import MomentumPolicy
from sim.policy_progressive import ProgressivePolicy
from sim.policy_apcv2 import APCv2Policy
from sim.policy_apcv3 import APCv3Policy
from sim.policy_apcv4 import APCv4Policy
from sim.policy_tdp import TDPPolicy, TDPNoSparseProbesPolicy, TDPMoreWeakAtLevelPolicy, TDPPlateauPrereqDemotionPolicy, TDPSlowProbeRampPolicy, TDPApcCarelessModePolicy, TDPReferenceFallbackPolicy
from sim.policy_hybrid import HybridRouterPolicy
from sim.policy_bayesian import BayesianRouterPolicy
from sim.runner import run

# name → factory(curriculum, gate, profile) -> Policy
POLICIES = {
    "reference": lambda cur, g, p: ReferencePolicy(cur, gate_type=g),
    "momentum": lambda cur, g, p: MomentumPolicy(cur, gate_type=g),
    "progressive": lambda cur, g, p: ProgressivePolicy(cur, gate_type=g),
    "apc-v2": lambda cur, g, p: APCv2Policy(cur, gate_type=g),
    "apc-v3": lambda cur, g, p: APCv3Policy(cur, gate_type=g),
    "apc-v4": lambda cur, g, p: APCv4Policy(cur, gate_type=g),
    "tdp": lambda cur, g, p: TDPPolicy(cur, gate_type=g),
    "tdp_no_sparse_probes": lambda cur, g, p: TDPNoSparseProbesPolicy(cur, gate_type=g),
    "tdp_more_weak_at_level": lambda cur, g, p: TDPMoreWeakAtLevelPolicy(cur, gate_type=g),
    "tdp_plateau_prereq_demotion": lambda cur, g, p: TDPPlateauPrereqDemotionPolicy(cur, gate_type=g),
    "tdp_slow_probe_ramp": lambda cur, g, p: TDPSlowProbeRampPolicy(cur, gate_type=g),
    "tdp_with_apc_careless_mode": lambda cur, g, p: TDPApcCarelessModePolicy(cur, gate_type=g),
    "tdp_reference_fallback": lambda cur, g, p: TDPReferenceFallbackPolicy(cur, gate_type=g),
    "hybrid_router": lambda cur, g, p: HybridRouterPolicy(cur, gate_type=g, profile_name=p),
    "bayesian_router": lambda cur, g, p: BayesianRouterPolicy(cur, gate_type=g),
    "fixed": lambda cur, g, p: FixedPolicy(cur),
    "random": lambda cur, g, p: RandomPolicy(cur, seed=7),
}

def _resolve(names: str, available: list[str]) -> list[str]:
    if names.strip().lower() == "all":
        return available
    chosen = [n.strip() for n in names.split(",") if n.strip()]
    bad = [n for n in chosen if n not in available]
    if bad:
        raise SystemExit(f"unknown: {bad}; available: {available}")
    return chosen

def worker_run(gate: str, prof: str, pol: str, seed: int, sessions: int):
    # This must be top-level for pickling
    factory = lambda cur: POLICIES[pol](cur, gate, prof)
    res = run(factory, prof, sessions=sessions, seed=seed)
    return gate, prof, pol, seed, res

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="GreekΦωνή adaptive-progression simulator")
    ap.add_argument("--profiles", default="all", help="comma list or 'all'")
    ap.add_argument("--policies", default="all", help="comma list or 'all'")
    ap.add_argument("--sessions", type=int, default=600)
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--gates", default="A", help="comma list of gates A,B,C,C2,D,E,F,G,G2")
    ap.add_argument("--out", default="report.md", help="optional markdown report path")
    args = ap.parse_args(argv)

    profiles = _resolve(args.profiles, list(PROFILES))
    policies = _resolve(args.policies, list(POLICIES))
    gates = _resolve(args.gates, ["A", "B", "C", "C2", "D", "E", "F", "G", "G2"])

    tasks = []
    for gate in gates:
        for prof in profiles:
            for pol in policies:
                for seed in range(args.seeds):
                    tasks.append((gate, prof, pol, seed, args.sessions))

    total_runs = len(tasks)
    completed_runs = 0
    
    # Store results
    raw_results = {g: {pr: {po: [] for po in policies} for pr in profiles} for g in gates}

    print(f"Starting {total_runs} simulation tasks across multiple cores...")

    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = {executor.submit(worker_run, *t): t for t in tasks}
        for future in concurrent.futures.as_completed(futures):
            g, pr, po, s, res = future.result()
            raw_results[g][pr][po].append(res)
            
            completed_runs += 1
            percent = int((completed_runs / total_runs) * 100)
            bar = ('=' * (percent // 2)).ljust(50)
            sys.stdout.write(f"\rProgress: [{bar}] {percent}% ({completed_runs}/{total_runs})")
            sys.stdout.flush()

    print("\n")

    full_stats = []

    for gate in gates:
        for prof in profiles:
            for pol in policies:
                runs = raw_results[gate][prof][pol]
                if not runs:
                    continue
                
                n_runs = len(runs)
                fails_prog = sum(1 for r in runs if r.failure_type == "progression_fail")
                fails_ret = sum(1 for r in runs if r.failure_type == "retention_fail")
                fails_trans = sum(1 for r in runs if r.failure_type == "transfer_fail")
                fails_ev = sum(1 for r in runs if r.failure_type == "evidence_fail")
                fails_time = sum(1 for r in runs if r.failure_type == "timeout_fail")
                
                s_a2 = [r.sessions_to_a2 for r in runs if r.sessions_to_a2 is not None]
                
                mean_s = sum(s_a2)/len(s_a2) if s_a2 else None
                med_s = statistics.median(s_a2) if s_a2 else None
                std_s = statistics.stdev(s_a2) if len(s_a2) > 1 else 0.0
                min_s = min(s_a2) if s_a2 else None
                max_s = max(s_a2) if s_a2 else None
                
                ret_60 = [r.retention_stats.get("60d", {}).get("mean", 0) for r in runs]
                mean_r60 = sum(ret_60)/len(ret_60) if ret_60 else 0.0
                
                trans = [r.transfer_accuracy for r in runs]
                mean_t = sum(trans)/len(trans) if trans else 0.0
                
                full_stats.append({
                    "gate": gate, "profile": prof, "policy": pol,
                    "sessions_to_a2": {"mean": mean_s, "median": med_s, "stdev": std_s, "min": min_s, "max": max_s},
                    "total": n_runs,
                    "fails_prog": fails_prog,
                    "fails_ret": fails_ret,
                    "fails_trans": fails_trans,
                    "fails_ev": fails_ev,
                    "fails_time": fails_time,
                    "retention_60d": mean_r60,
                    "transfer_acc": mean_t,
                    "diagnostics": [r.failure_diagnostics for r in runs if r.failure_type]
                })

    # Global Scoreboards
    prog_sb = []
    qual_sb = []
    prod_sb = []
    
    for pol in policies:
        pol_stats = [r for r in full_stats if r["policy"] == pol]
        if not pol_stats: continue
        
        total = sum(r["total"] for r in pol_stats)
        
        # Progression: Reached A2 (no timeout, evidence, or progression fail)
        f_prog = sum(r["fails_prog"] + r["fails_time"] + r["fails_ev"] for r in pol_stats)
        p_prog = total - f_prog
        prog_rate = p_prog / total if total else 0.0
        
        # Quality: Passed ret/trans out of those that passed progression
        f_qual = sum(r["fails_ret"] + r["fails_trans"] for r in pol_stats)
        p_qual = p_prog - f_qual
        qual_rate = p_qual / p_prog if p_prog > 0 else 0.0
        
        # Production: Passed everything
        prod_rate = p_qual / total if total else 0.0
        
        valid_means = [r["sessions_to_a2"]["mean"] for r in pol_stats if r["sessions_to_a2"]["mean"] is not None]
        avg_sess = sum(valid_means) / len(valid_means) if valid_means else float('inf')
        
        prog_sb.append({"policy": pol, "pass_rate": prog_rate, "avg_sess": avg_sess})
        qual_sb.append({"policy": pol, "pass_rate": qual_rate, "avg_sess": avg_sess})
        prod_sb.append({"policy": pol, "pass_rate": prod_rate, "avg_sess": avg_sess})
        
    prog_sb.sort(key=lambda x: (-x["pass_rate"], x["avg_sess"]))
    qual_sb.sort(key=lambda x: (-x["pass_rate"], x["avg_sess"]))
    prod_sb.sort(key=lambda x: (-x["pass_rate"], x["avg_sess"]))

    print("=== A. PROGRESSION-ONLY SCOREBOARD ===")
    for i, sb in enumerate(prog_sb):
        print(f"{i+1}. {sb['policy'].ljust(25)} | Passed: {sb['pass_rate']:.0%}")
        
    print("\n=== B. QUALITY-ONLY SCOREBOARD (If Reached A2) ===")
    for i, sb in enumerate(qual_sb):
        print(f"{i+1}. {sb['policy'].ljust(25)} | Quality Passed: {sb['pass_rate']:.0%}")
        
    print("\n=== C. COMBINED PRODUCTION SCOREBOARD ===")
    for i, sb in enumerate(prod_sb):
        avg_s = f"{sb['avg_sess']:.1f}" if sb['avg_sess'] != float('inf') else "N/A"
        print(f"{i+1}. {sb['policy'].ljust(25)} | Total Passed: {sb['pass_rate']:.0%} | Avg Sess: {avg_s}")

    if args.out:
        _write_report(args.out, prog_sb, qual_sb, prod_sb, full_stats, args)
        print(f"\nReport written to {args.out}")
    return 0

def _write_report(path: str, prog_sb: list[dict], qual_sb: list[dict], prod_sb: list[dict], stats: list[dict], args) -> None:
    lines = [
        "# GreekΦωνή — Simulation Run Report",
        "",
        f"- sessions: {args.sessions} · seeds: {args.seeds} · gates: {args.gates}",
        "",
        "## A. Progression-Only Scoreboard",
        "| Rank | Policy | Progression Pass Rate |",
        "|---|---|---|",
    ]
    for i, sb in enumerate(prog_sb):
        lines.append(f"| {i+1} | {sb['policy']} | {sb['pass_rate']:.0%} |")
        
    lines.extend([
        "",
        "## B. Quality-Only Scoreboard (Given Progression)",
        "| Rank | Policy | Quality Pass Rate |",
        "|---|---|---|",
    ])
    for i, sb in enumerate(qual_sb):
        lines.append(f"| {i+1} | {sb['policy']} | {sb['pass_rate']:.0%} |")
        
    lines.extend([
        "",
        "## C. Combined Production Scoreboard",
        "| Rank | Policy | Overall Pass Rate | Avg Sessions (When Passed) |",
        "|---|---|---|---|",
    ])
    for i, sb in enumerate(prod_sb):
        avg_s = f"{sb['avg_sess']:.1f}" if sb['avg_sess'] != float('inf') else "N/A"
        lines.append(f"| {i+1} | {sb['policy']} | {sb['pass_rate']:.0%} | {avg_s} |")

    lines.extend([
        "",
        "## Detailed Failure Categories",
        "| gate | profile | policy | prog_fail% | ret_fail% | trans_fail% | ev_fail% | time_fail% | mean_sess | ret_60d | trans |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    
    for r in stats:
        s = r["sessions_to_a2"]
        t = r["total"]
        pf = r["fails_prog"] / t
        rf = r["fails_ret"] / t
        tf = r["fails_trans"] / t
        ef = r["fails_ev"] / t
        timf = r["fails_time"] / t
        
        lines.append(
            f"| {r['gate']} | {r['profile']} | {r['policy']} | {pf:.0%} | {rf:.0%} | {tf:.0%} | {ef:.0%} | {timf:.0%} | "
            f"{round(s['mean'],1) if s['mean'] else 'N/A'} | "
            f"{round(r['retention_60d'],3)} | {round(r['transfer_acc'],3)} |"
        )
    
    lines.extend(["", "## Failure Diagnostics Sample"])
    for r in stats:
        if r["diagnostics"]:
            lines.append(f"\n### {r['policy']} on {r['profile']} (Gate {r['gate']})")
            lines.append("```json\n" + json.dumps(r["diagnostics"][0], indent=2) + "\n```")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    raise SystemExit(main())
