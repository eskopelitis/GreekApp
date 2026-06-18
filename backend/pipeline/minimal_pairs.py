"""Greek minimal-pair drill generation for pronunciation repair (Phase 1).

The scorer classifies phoneme errors (see ``scorer.PHONEME_CLASSES``) and the
learner profile surfaces recurring substitution patterns (e.g. ``ɡ→ʝ``,
``ɡ→ɣ``, ``uː→u``, dropped ``j`` glides). This module turns those signals into
curated, *real* Modern Greek minimal/near-pairs and builds listening
(discrimination) + speaking (production) drill items, so a recurring phoneme
error becomes targeted practice on the exact contrast the learner collapses.

Pure logic, no I/O — safe to import anywhere and fully unit-testable.
"""
from __future__ import annotations

import re
from typing import Iterable, Optional

# ──────────────────────────────────────────────────────────────────────────
# Curated library. Every word is a real Modern Greek word; pairs are genuine
# minimal/near-pairs targeting one contrast. ``word_b == ""`` means a
# production-only drill (no two-word contrast exists, e.g. vowel length).
# ──────────────────────────────────────────────────────────────────────────
PAIRS: dict[str, list[dict]] = {
    # The γ series — the learner's biggest cluster (ɡ→ʝ, ɡ→ɣ, dʒ→ʝ).
    "gamma_series": [
        {"word_a": "γάτα", "word_b": "γκάζι", "ipa_a": "ˈɣata", "ipa_b": "ˈɡazi",
         "gloss_a": "cat", "gloss_b": "gas / throttle",
         "focus": "γ (soft [ɣ]) vs γκ (hard [g])"},
        {"word_a": "γέρος", "word_b": "γάτα", "ipa_a": "ˈʝeros", "ipa_b": "ˈɣata",
         "gloss_a": "old man", "gloss_b": "cat",
         "focus": "γ before ε/ι = [ʝ]; before α/ο/ου = [ɣ] — never an English hard g"},
    ],
    # The [ʝ] glide the learner drops (j→None, None→ja, i→None).
    "glide": [
        {"word_a": "γεια", "word_b": "μια", "ipa_a": "ʝa", "ipa_b": "mɲa",
         "gloss_a": "hi", "gloss_b": "one (fem.)",
         "focus": "Pronounce the [ʝ] onset in γεια / για — don't drop it"},
    ],
    # ο [o] vs ου [u] vs α [a] — vowel quality (ɑ→o, uː→u confusions).
    "vowel_quality": [
        {"word_a": "που", "word_b": "πω", "ipa_a": "pu", "ipa_b": "po",
         "gloss_a": "where / that", "gloss_b": "(that) I say",
         "focus": "ου [u] vs ω [o] — distinct Greek vowels"},
        {"word_a": "του", "word_b": "το", "ipa_a": "tu", "ipa_b": "to",
         "gloss_a": "his / to him", "gloss_b": "the / it",
         "focus": "ου [u] vs ο [o]"},
    ],
    # Greek has no long vowels — production-only "keep it short" drills (aː→a, uː→u).
    "vowel_length": [
        {"word_a": "καλά", "word_b": "", "ipa_a": "kaˈla", "ipa_b": "",
         "gloss_a": "well / good", "gloss_b": "",
         "focus": "Keep the stressed α short — Greek has no English-style long vowels"},
        {"word_a": "ώρα", "word_b": "", "ipa_a": "ˈora", "ipa_b": "",
         "gloss_a": "hour / time", "gloss_b": "",
         "focus": "Keep ω short and pure — no lengthening"},
    ],
    "fricatives": [
        {"word_a": "θέμα", "word_b": "δέμα", "ipa_a": "ˈθema", "ipa_b": "ˈðema",
         "gloss_a": "topic", "gloss_b": "parcel",
         "focus": "θ [θ] (voiceless) vs δ [ð] (voiced)"},
        {"word_a": "φάση", "word_b": "βάση", "ipa_a": "ˈfasi", "ipa_b": "ˈvasi",
         "gloss_a": "phase", "gloss_b": "base",
         "focus": "φ [f] vs β [v]"},
    ],
    "stops": [
        {"word_a": "πες", "word_b": "μπες", "ipa_a": "pes", "ipa_b": "bes",
         "gloss_a": "say!", "gloss_b": "go in!",
         "focus": "π [p] vs μπ [b] — μπ/ντ/γκ are the voiced stops"},
    ],
    "liquids": [
        {"word_a": "λέω", "word_b": "ρέω", "ipa_a": "ˈleo", "ipa_b": "ˈreo",
         "gloss_a": "I say", "gloss_b": "I flow",
         "focus": "λ [l] vs ρ (tapped [ɾ])"},
        {"word_a": "καλό", "word_b": "καρό", "ipa_a": "kaˈlo", "ipa_b": "kaˈro",
         "gloss_a": "good", "gloss_b": "checked / plaid",
         "focus": "λ [l] vs ρ [ɾ]"},
    ],
}

# scorer.PHONEME_CLASSES name → drill categories.
CLASS_TO_CATEGORIES: dict[str, list[str]] = {
    "fricatives": ["fricatives"],
    "vowels": ["vowel_quality", "vowel_length"],
    "stops": ["stops"],
    "clusters": ["stops"],
    "liquids": ["liquids"],
    "nasals": [],
    "other": [],
}

_CLASS_HINTS: dict[str, str] = {
    "fricatives": "Focus on θ vs δ and φ vs β — Greek fricatives, not stops.",
    "vowels": "Keep the five Greek vowels short and pure; mind ο [o] vs ου [u].",
    "stops": "Greek μπ/ντ/γκ are the voiced stops [b] / [d] / [g].",
    "liquids": "Tap the ρ lightly ([ɾ]); keep λ clear.",
}

# Substitution token-set rules: if both phonemes of a substitution fall in the
# same set (and differ), it maps to that category.
_SUB_RULES: list[tuple[set[str], str]] = [
    ({"ɡ", "g", "ɣ", "ʝ", "j", "dʒ"}, "gamma_series"),
    ({"u", "uː", "o", "ɔ", "ɑ", "a", "aː"}, "vowel_quality"),
    ({"θ", "ð", "f", "v", "x", "s", "z", "ç"}, "fricatives"),
    ({"p", "b", "t", "d", "k"}, "stops"),
    ({"l", "r", "ɾ"}, "liquids"),
]

_GLIDE_TOKENS = {"j", "ʝ", "i", "ja"}
_ARROW = re.compile(r"\s*(?:→|->|⟶|⇒|/|:|\s)\s*")


def _norm(token: Optional[str]) -> str:
    """Normalise a phoneme token; treat None / 'None' / '' as empty."""
    t = str(token or "").strip()
    return "" if t.lower() == "none" else t


def _dedupe(seq: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in seq:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def parse_substitution(text: str) -> Optional[tuple[str, str]]:
    """Parse a substitution string like ``"ɡ→ʝ"`` / ``"i→None"`` / ``"u/o"``
    into ``(produced, expected)``. Returns None if it can't be split in two."""
    parts = [p for p in _ARROW.split(str(text or "").strip()) if p != ""]
    if len(parts) < 2:
        return None
    return parts[0], parts[1]


def categories_for_substitution(produced: Optional[str], expected: Optional[str]) -> list[str]:
    """Map a phoneme substitution to the drill categories that train it."""
    p, e = _norm(produced), _norm(expected)
    raw_p, raw_e = str(produced or ""), str(expected or "")
    cats: list[str] = []

    # Vowel length: an explicit length mark anywhere.
    if "ː" in raw_p or "ː" in raw_e:
        cats.append("vowel_length")

    # Dropped / inserted glide: one side empty, the other a glide-ish token.
    if (not p or not e) and ({p, e} & _GLIDE_TOKENS):
        cats.append("glide")

    # Both-token category rules.
    if p and e and p != e:
        for tokens, cat in _SUB_RULES:
            if p in tokens and e in tokens:
                cats.append(cat)
                break

    return _dedupe(cats)


def categories_for_class(cls: str) -> list[str]:
    return list(CLASS_TO_CATEGORIES.get(str(cls or "").strip().lower(), []))


def class_hint(cls: str) -> str:
    return _CLASS_HINTS.get(str(cls or "").strip().lower(), "Practise these sounds in isolation.")


def pairs_for_class(cls: str) -> list[dict]:
    """Two-word minimal pairs for a phoneme class, in the shape
    ``scorer.diagnostic`` expects: ``{word_a, word_b, focus}``."""
    out: list[dict] = []
    for cat in categories_for_class(cls):
        for p in PAIRS.get(cat, []):
            if p.get("word_b"):
                out.append({"word_a": p["word_a"], "word_b": p["word_b"], "focus": p["focus"]})
    return out


def _drill_items(category: str, pair: dict, idx: int) -> list[dict]:
    base = f"mp:{category}:{idx + 1}"
    a = pair["word_a"]
    b = pair.get("word_b", "")
    items: list[dict] = []
    if b:
        items.append({
            "id": f"{base}:listen",
            "type": "minimal_pair_listen",
            "prompt": "Listen — which word is it?",
            "greek": a,
            "answer": a,
            "options": [a, b],
            "english": f"{pair.get('gloss_a', '')} vs {pair.get('gloss_b', '')}".strip(" vs"),
            "ipa": [pair.get("ipa_a", ""), pair.get("ipa_b", "")],
            "focus": pair["focus"],
        })
    say_gloss = f" ({pair['gloss_a']})" if pair.get("gloss_a") else ""
    items.append({
        "id": f"{base}:say",
        "type": "shadow",
        "prompt": f"Say it: {a}{say_gloss}",
        "greek": a,
        "answer": a,
        "english": pair.get("gloss_a", ""),
        "ipa": pair.get("ipa_a", ""),
        "focus": pair["focus"],
        "hint": pair["focus"],
    })
    return items


def build_drills(
    categories: Optional[Iterable[str]] = None,
    error_classes: Optional[Iterable[str]] = None,
    substitutions: Optional[Iterable] = None,
    n: int = 6,
) -> list[dict]:
    """Build up to ``n`` interleaved minimal-pair drill items from any mix of
    explicit categories, phoneme-class names, and substitution signals.

    ``substitutions`` accepts ``"ɡ→ʝ"`` strings or ``(produced, expected)``
    tuples. Returns a flat list of drill items (listening + speaking)."""
    cats: list[str] = list(categories or [])
    for cls in (error_classes or []):
        cats.extend(categories_for_class(cls))
    for sub in (substitutions or []):
        if isinstance(sub, str):
            parsed = parse_substitution(sub)
            if parsed:
                cats.extend(categories_for_substitution(*parsed))
        elif sub:
            produced = sub[0]
            expected = sub[1] if len(sub) > 1 else ""
            cats.extend(categories_for_substitution(produced, expected))

    cats = _dedupe(c for c in cats if c in PAIRS)

    items: list[dict] = []
    for cat in cats:
        for idx, pair in enumerate(PAIRS[cat]):
            items.extend(_drill_items(cat, pair, idx))
    return items[:n]
