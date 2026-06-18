from pipeline import minimal_pairs
from pipeline.scorer import diagnostic


def test_substitution_mapping_targets_gamma_series():
    cats = minimal_pairs.categories_for_substitution("g", "j")

    assert cats == ["gamma_series"]


def test_build_drills_interleaves_listening_and_shadow_items():
    drills = minimal_pairs.build_drills(substitutions=[("g", "j")], n=4)

    assert drills
    assert drills[0]["type"] == "minimal_pair_listen"
    assert any(item["type"] == "shadow" for item in drills)
    assert all(item["answer"] for item in drills)


def test_scorer_diagnostic_uses_curated_minimal_pairs():
    errors = [
        {"type": "substitution", "produced": "f", "expected": "v"},
        {"type": "substitution", "produced": "v", "expected": "f"},
        {"type": "substitution", "produced": "f", "expected": "v"},
        {"type": "substitution", "produced": "v", "expected": "f"},
        {"type": "substitution", "produced": "f", "expected": "v"},
    ]

    result = diagnostic(errors)

    assert "fricatives" in result
    assert result["fricatives"]["minimal_pairs"]
    assert "Greek fricatives" in result["fricatives"]["message"]
