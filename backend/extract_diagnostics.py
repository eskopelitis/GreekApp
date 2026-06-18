import json
from sim.learner import PROFILES
from sim.policy_bayesian import BayesianRouterPolicy
from sim.policy_tdp import TDPPolicy
from sim.runner import run

def inspect_gate(gate, profile, pol_class):
    res = run(lambda cur: pol_class(cur, gate), profile, sessions=600, seed=10)
    
    diag = res.failure_diagnostics
    closest = None
    missing_evidence = []
    
    if "unmastered" in diag and diag["unmastered"]:
        un = diag["unmastered"]
        un.sort(key=lambda x: x.get('attempts', -1), reverse=True)
        closest = un[0]
        
        # Check what's missing for Gate G2
        if gate == "G2":
            if closest.get('bridge_count', 0) == 0: missing_evidence.append('bridge')
            if closest.get('at_level_count', 0) == 0: missing_evidence.append('at_level')
            if closest.get('production_count', 0) == 0: missing_evidence.append('production')
            if closest.get('gate_g2_zpd_attempts', closest.get('zpd_count', 0)) < 3: missing_evidence.append('zpd_volume')
        
    print(f"### Gate {gate} | {pol_class.name} | {profile}")
    print(f"- **Failure Type:** {res.failure_type}")
    print(f"- **Retention Score (60d):** {res.retention_stats.get('60d', {}).get('mean', 0):.2f}")
    print(f"- **Transfer Score:** {res.transfer_accuracy:.2f}")
    
    if closest:
        print(f"- **Closest Concept/Dim:** {closest['concept']} / {closest['dim']}")
        print(f"- **Theta:** {closest.get('theta', 0):.2f}")
        print(f"- **Attempts:** {closest.get('attempts', 0)}")
        print(f"- **At-level probe count:** {closest.get('at_level_count', 0)}")
        print(f"- **Production proof count:** {closest.get('production_count', 0)}")
        print(f"- **ZPD count:** {closest.get('zpd_count', 0)}")
        print(f"- **Bridge count:** {closest.get('bridge_count', 0)}")
        if gate == "G2":
            print("  Top 5 unmastered by attempts:")
            for i, u in enumerate(un[:5]):
                print(f"  {i+1}. {u['concept']}/{u['dim']} - attempts: {u.get('attempts', 0)}, theta: {u.get('theta', 0):.2f}, mastered: {u.get('mastered', False)}")
        
    print(f"### Gate {gate} | {pol_class.name} | {profile}")
    print("\n")

for gate in ["C2", "G2"]:
    for profile in ["fast", "forgetter"]:
        inspect_gate(gate, profile, BayesianRouterPolicy)
