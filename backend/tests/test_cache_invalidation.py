"""Cache version is derived from builder source, not a hand-bumped int.

Guards the stale-lesson bug class (A1-U01 duplicate exercises, obs 288-323):
editing a builder must change its cache version automatically, so caches written
by the old code are treated as stale and regenerated instead of served forever.
"""
import hashlib
from pathlib import Path

from pipeline import curated_lessons, media
from pipeline.curated_lessons import CURATED_EXERCISE_VERSION, curated_exercises_fresh
from pipeline.media import _UNIT1_EXERCISE_VERSION, unit1_exercises_fresh


def _source_hash(module) -> str:
    return "h" + hashlib.sha1(Path(module.__file__).read_bytes()).hexdigest()[:11]


def test_versions_track_source_not_a_static_int():
    assert CURATED_EXERCISE_VERSION == _source_hash(curated_lessons)
    assert _UNIT1_EXERCISE_VERSION == _source_hash(media)
    assert not isinstance(CURATED_EXERCISE_VERSION, int)
    assert not isinstance(_UNIT1_EXERCISE_VERSION, int)


def test_old_int_stamped_cache_is_stale():
    # Legacy caches carry integer stamps -> must now read as stale -> regenerate.
    assert curated_exercises_fresh([{"_curated_generation_version": 5}]) is False
    assert unit1_exercises_fresh([{"_unit1_generation_version": 3}]) is False


def test_current_hash_stamp_is_fresh():
    assert curated_exercises_fresh(
        [{"_curated_generation_version": CURATED_EXERCISE_VERSION}]
    ) is True
    assert unit1_exercises_fresh(
        [{"_unit1_generation_version": _UNIT1_EXERCISE_VERSION}]
    ) is True
