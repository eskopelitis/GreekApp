from pipeline.prosody import stress_coach, stress_profile, word_stress


def test_word_stress_finds_tonos_syllable():
    result = word_stress("καλημέρα")

    assert result["syllables"] == ["κα", "λη", "μέ", "ρα"]
    assert result["stressed_syllable"] == 2
    assert result["stress_marked"] is True


def test_stress_profile_distinguishes_meaning_changing_pairs():
    when = stress_profile("πότε")["words"][0]
    never = stress_profile("ποτέ")["words"][0]

    assert when["plain"] == never["plain"] == "ποτε"
    assert when["stressed_syllable"] != never["stressed_syllable"]


def test_stress_coach_reports_reference_without_audio_claims():
    coach = stress_coach("καλημέρα")

    assert coach["available"] is True
    assert coach["audio_stress_detected"] is False
    assert coach["reference"]["has_marked_stress"] is True
    assert coach["messages"]
