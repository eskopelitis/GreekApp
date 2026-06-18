from pipeline.conversation import build_recast_prompts


def test_build_recast_prompts_elicits_corrected_production():
    prompts = build_recast_prompts(
        [{
            "error_type": "wrong_case",
            "expected_form": "το αεροδρόμιο",
            "actual_form": "ο αεροδρόμιο",
        }],
        turn={"id": 12, "text_el": "ο αεροδρόμιο"},
    )

    assert prompts == [{
        "turn_id": 12,
        "type": "recast_prompt",
        "you_said": "ο αεροδρόμιο",
        "natural_greek": "το αεροδρόμιο",
        "prompt": "Try it again: το αεροδρόμιο",
        "why": "wrong_case",
        "source": "post_conversation",
    }]


def test_build_recast_prompts_skips_empty_or_identical_forms():
    prompts = build_recast_prompts([
        {"expected_form": "", "actual_form": "γεια"},
        {"expected_form": "γεια", "actual_form": "γεια"},
    ])

    assert prompts == []
