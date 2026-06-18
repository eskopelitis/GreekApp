"""Curated A1/A2 Learn Path catalog and deterministic lesson bodies.

The app can still generate adaptive variants, but A1/A2 should not feel like a
random vocabulary sampler. This module gives the compact runtime an authored
path and a stable exercise body for every A1/A2 node.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

# ponytail: cache version = hash of this file's source, so editing any builder here
# auto-invalidates curated caches — kills the "forgot to bump the int" stale-lesson
# bug class (A1-U01 duplicate exercises). Ceiling: comment/whitespace edits also
# invalidate (cheap — regen is deterministic). Upgrade path: hash
# inspect.getsource(builder) per node if blanket regen ever costs too much.
try:
    CURATED_EXERCISE_VERSION = "h" + hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:11]
except OSError:  # frozen/zipped deploy where source isn't readable on disk
    CURATED_EXERCISE_VERSION = "h-curated-static"


def _item(greek: str, english: str, ipa: str = "", example_el: str = "",
          example_en: str = "") -> dict:
    return {
        "greek": greek,
        "english": english,
        "ipa": ipa,
        "example_el": example_el,
        "example_en": example_en,
    }


PATH_UNITS = [
    {
        "id": "A1-U01", "level": "A1", "tone": "terra",
        "eyebrow": "A1 · Survival Greek", "title": "Start Speaking Greek",
        "can_do": "Greet someone, introduce yourself, say your name and origin.",
        "nodes": [
            {"kind": "pronunciation", "caption": "Alphabet & First Sounds"},
            {"kind": "lesson", "caption": "Greetings & Intros"},
            {"kind": "sentence_builder", "caption": "Name & Origin"},
            {"kind": "conversation_challenge", "caption": "Meeting Someone"},
            {"kind": "checkpoint", "caption": "Unit 1 Checkpoint"},
        ],
        "items": [
            _item("γεια", "hello", "ʝa", "Γεια σου!", "Hi!"),
            _item("καλημέρα", "good morning", "kaliˈmera", "Καλημέρα σας.", "Good morning."),
            _item("με λένε", "my name is", "me ˈlene", "Με λένε Άννα.", "My name is Anna."),
            _item("είμαι από", "I am from", "ˈime aˈpo", "Είμαι από την Αμερική.", "I am from America."),
            _item("χαίρω πολύ", "nice to meet you", "ˈçero poˈli", "Χαίρω πολύ.", "Nice to meet you."),
        ],
        "anchor_el": "Γεια σου! Με λένε Άννα, είμαι από την Αμερική.",
        "anchor_en": "Hi! My name is Anna, I am from America.",
        "grammar_tip": "Use Με λένε for a natural introduction. With countries, say από + article: από την Αμερική.",
        "pronunciation_tip": "Keep γεια as one smooth /ʝa/ glide and keep the stress mark loud enough to hear.",
        "roleplay": "A new acquaintance asks your name and where you are from.",
    },
    {
        "id": "A1-U02", "level": "A1", "tone": "aegean",
        "eyebrow": "A1 · Survival Greek", "title": "Café and Food",
        "can_do": "Order a drink or snack, add a small request, and ask for the bill.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Café & Food Words"},
            {"kind": "lesson", "caption": "Ordering at a Café"},
            {"kind": "sentence_builder", "caption": "Accusative Orders"},
            {"kind": "conversation_challenge", "caption": "At the Café"},
            {"kind": "checkpoint", "caption": "Unit 2 Checkpoint"},
        ],
        "items": [
            _item("έναν καφέ", "a coffee", "ˈenan kaˈfe", "Να πάρω έναν καφέ;", "Can I get a coffee?"),
            _item("ένα νερό", "a water", "ˈena neˈro", "Μου βάζετε κι ένα νερό;", "Can you add a water?"),
            _item("τσάι", "tea", "tsai", "Ένα τσάι, παρακαλώ.", "A tea, please."),
            _item("χυμό πορτοκάλι", "orange juice", "çiˈmo portoˈkali", "Να πάρω έναν χυμό πορτοκάλι;", "Can I get an orange juice?"),
            _item("μία τυρόπιτα", "a cheese pie", "miˈa tiˈropita", "Μία τυρόπιτα, παρακαλώ.", "A cheese pie, please."),
            _item("σκέτο", "plain / no sugar", "ˈsketo", "Τον καφέ σκέτο.", "The coffee plain."),
            _item("τον λογαριασμό", "the bill", "ton loɣariazˈmo", "Τον λογαριασμό, παρακαλώ.", "The bill, please."),
            _item("χωρίς ζάχαρη", "without sugar", "xoˈris ˈzaxari", "Χωρίς ζάχαρη, παρακαλώ.", "Without sugar, please."),
            _item("για εδώ", "for here", "ʝa eˈðo", "Για εδώ, παρακαλώ.", "For here, please."),
            _item("πακέτο", "takeaway", "paˈceto", "Πακέτο, παρακαλώ.", "Takeaway, please."),
        ],
        "anchor_el": "Να πάρω έναν καφέ σκέτο κι ένα νερό; Τον λογαριασμό, παρακαλώ.",
        "anchor_en": "Can I get a plain coffee and a water? The bill, please.",
        "grammar_tip": "When ordering, masculine ένας καφές becomes έναν καφέ after Να πάρω.",
        "pronunciation_tip": "Keep χ in χωρίς airy, not like English k.",
        "roleplay": "You are at a café ordering a coffee, water, and the bill.",
    },
    {
        "id": "A1-U03", "level": "A1", "tone": "gold",
        "eyebrow": "A1 · Survival Greek", "title": "Shopping and Prices",
        "can_do": "Ask prices, name quantities, pay, and say you will take something.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Numbers & Prices"},
            {"kind": "lesson", "caption": "Asking Prices & Buying"},
            {"kind": "pronunciation", "caption": "αυ/ευ & Stress"},
            {"kind": "conversation_challenge", "caption": "At the Market"},
            {"kind": "checkpoint", "caption": "Unit 3 Checkpoint"},
        ],
        "items": [
            _item("πόσο κάνει;", "how much is it?", "ˈposo ˈkani", "Πόσο κάνει αυτό;", "How much is this?"),
            _item("ένα κιλό", "one kilo", "ˈena ciˈlo", "Θέλω ένα κιλό μήλα.", "I want one kilo of apples."),
            _item("θα το πάρω", "I'll take it", "θa to ˈparo", "Ωραία, θα το πάρω.", "Great, I'll take it."),
            _item("με κάρτα", "by card", "me ˈkarta", "Πληρώνω με κάρτα.", "I pay by card."),
            _item("ακριβό", "expensive", "akriˈvo", "Είναι λίγο ακριβό.", "It is a little expensive."),
        ],
        "anchor_el": "Πόσο κάνει αυτό; Είναι λίγο ακριβό, αλλά θα το πάρω με κάρτα.",
        "anchor_en": "How much is this? It is a little expensive, but I'll take it by card.",
        "grammar_tip": "Use πόσο κάνει for one item and πόσο κάνουν for plural items.",
        "pronunciation_tip": "αυ/ευ changes by context: αυτό starts /af/, ευχαριστώ starts /efx/.",
        "roleplay": "You are buying fruit at a market and paying by card.",
    },
    {
        "id": "A1-U04", "level": "A1", "tone": "aegean",
        "eyebrow": "A1 · Survival Greek", "title": "Directions and Transport",
        "can_do": "Ask where something is and understand simple directions.",
        "nodes": [
            {"kind": "lesson", "caption": "Asking for Directions"},
            {"kind": "sentence_builder", "caption": "Prepositions of Place"},
            {"kind": "pronunciation", "caption": "στρ/μπ Clusters"},
            {"kind": "conversation_challenge", "caption": "Finding Your Way"},
            {"kind": "checkpoint", "caption": "Unit 4 Checkpoint"},
        ],
        "items": [
            _item("πού είναι", "where is", "pu ˈine", "Πού είναι ο σταθμός;", "Where is the station?"),
            _item("ευθεία", "straight ahead", "efˈθia", "Πηγαίνετε ευθεία.", "Go straight ahead."),
            _item("δεξιά", "right", "ðekˈsja", "Στρίψτε δεξιά.", "Turn right."),
            _item("αριστερά", "left", "aristeˈra", "Στρίψτε αριστερά.", "Turn left."),
            _item("δίπλα σε", "next to", "ˈðipla se", "Το φαρμακείο είναι δίπλα στην τράπεζα.", "The pharmacy is next to the bank."),
        ],
        "anchor_el": "Με συγχωρείτε, πού είναι ο σταθμός; Πηγαίνετε ευθεία και μετά δεξιά.",
        "anchor_en": "Excuse me, where is the station? Go straight and then right.",
        "grammar_tip": "Use πού είναι + article + place. For location, δίπλα σε becomes δίπλα στο/στην.",
        "pronunciation_tip": "In στρίψτε, keep στρ as a clean cluster without adding an extra vowel.",
        "roleplay": "You are lost and ask how to get to the station.",
    },
    {
        "id": "A1-U05", "level": "A1", "tone": "terra",
        "eyebrow": "A1 · Survival Greek", "title": "Daily Life and Family",
        "can_do": "Talk simply about family, time, routines, likes, and wants.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Family & Time"},
            {"kind": "lesson", "caption": "Family & Possessives"},
            {"kind": "sentence_builder", "caption": "Routine & Time"},
            {"kind": "conversation_challenge", "caption": "Your Day & Family"},
            {"kind": "checkpoint", "caption": "Unit 5 Checkpoint"},
        ],
        "items": [
            _item("η μητέρα μου", "my mother", "i miˈtera mu", "Αυτή είναι η μητέρα μου.", "This is my mother."),
            _item("ο πατέρας μου", "my father", "o paˈteras mu", "Αυτός είναι ο πατέρας μου.", "This is my father."),
            _item("έχω έναν αδελφό", "I have a brother", "ˈexo ˈenan aðelˈfo", "Έχω έναν αδελφό.", "I have a brother."),
            _item("στις εφτά", "at seven", "stis eˈfta", "Ξυπνάω στις εφτά.", "I wake up at seven."),
            _item("μου αρέσει", "I like", "mu aˈresi", "Μου αρέσει ο καφές.", "I like coffee."),
        ],
        "anchor_el": "Έχω έναν αδελφό. Ξυπνάω στις εφτά και μου αρέσει ο καφές.",
        "anchor_en": "I have a brother. I wake up at seven and I like coffee.",
        "grammar_tip": "Possessive μου comes after the noun: η μητέρα μου, ο πατέρας μου.",
        "pronunciation_tip": "Do not reduce unstressed vowels in longer routine sentences.",
        "roleplay": "A friend asks about your family and a normal day.",
    },
    {
        "id": "A1-U06", "level": "A1", "tone": "gold",
        "eyebrow": "A1 · Survival Greek", "title": "Review & Survival Challenge",
        "can_do": "Combine A1 survival tasks in one practical spoken sequence.",
        "nodes": [
            {"kind": "review", "caption": "Grammar & Vocab Review"},
            {"kind": "review", "caption": "Pronunciation Review"},
            {"kind": "conversation_challenge", "caption": "Mixed Survival"},
            {"kind": "boss_challenge", "caption": "A1 Survival Challenge"},
            {"kind": "checkpoint", "caption": "A1 Section Gate"},
        ],
        "items": [
            _item("με λένε", "my name is", "me ˈlene", "Με λένε Άννα.", "My name is Anna."),
            _item("έναν καφέ", "a coffee", "ˈenan kaˈfe", "Να πάρω έναν καφέ;", "Can I get a coffee?"),
            _item("πόσο κάνει;", "how much is it?", "ˈposo ˈkani", "Πόσο κάνει αυτό;", "How much is this?"),
            _item("πού είναι ο σταθμός;", "where is the station?", "pu ˈine o staθˈmos", "Πού είναι ο σταθμός;", "Where is the station?"),
            _item("μου αρέσει", "I like", "mu aˈresi", "Μου αρέσει ο καφές.", "I like coffee."),
        ],
        "anchor_el": "Γεια σας. Με λένε Άννα. Να πάρω έναν καφέ και να ρωτήσω πού είναι ο σταθμός;",
        "anchor_en": "Hello. My name is Anna. Can I get a coffee and ask where the station is?",
        "grammar_tip": "This review mixes είμαι, articles, accusative orders, questions, and possessives.",
        "pronunciation_tip": "Keep γ/χ, θ/δ, stress, and αυ/ευ clear while speaking in full phrases.",
        "roleplay": "A survival challenge: introduce yourself, order, ask a price, and ask directions.",
    },
    {
        "id": "A2-U01", "level": "A2", "tone": "aegean",
        "eyebrow": "A2 · Everyday Greek", "title": "Daily Routines",
        "can_do": "Describe your routine with sequence words and common -μαι verbs.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Routine Words"},
            {"kind": "lesson", "caption": "Habits & Sequences"},
            {"kind": "sentence_builder", "caption": "Reflexive Daily Verbs"},
            {"kind": "conversation_challenge", "caption": "Your Routine"},
            {"kind": "checkpoint", "caption": "Unit 1 Checkpoint"},
        ],
        "items": [
            _item("συνήθως", "usually", "siˈniθos", "Συνήθως ξυπνάω στις εφτά.", "I usually wake up at seven."),
            _item("ξυπνάω", "I wake up", "ksipˈnao", "Ξυπνάω νωρίς.", "I wake up early."),
            _item("ντύνομαι", "I get dressed", "ˈdinome", "Ντύνομαι γρήγορα.", "I get dressed quickly."),
            _item("γυρίζω σπίτι", "I return home", "ʝiˈrizo ˈspiti", "Το βράδυ γυρίζω σπίτι.", "In the evening I return home."),
            _item("ξεκουράζομαι", "I rest", "ksekuraˈzome", "Την Κυριακή ξεκουράζομαι.", "On Sunday I rest."),
        ],
        "anchor_el": "Συνήθως ξυπνάω στις εφτά, ντύνομαι γρήγορα και μετά γυρίζω σπίτι αργά.",
        "anchor_en": "I usually wake up at seven, get dressed quickly, and then return home late.",
        "grammar_tip": "Many routine verbs end in -μαι: ντύνομαι, ξεκουράζομαι, κοιμάμαι.",
        "pronunciation_tip": "Keep unstressed vowels present in longer routine sentences.",
        "roleplay": "A classmate asks what your normal weekday looks like.",
    },
    {
        "id": "A2-U02", "level": "A2", "tone": "terra",
        "eyebrow": "A2 · Everyday Greek", "title": "Past Events",
        "can_do": "Narrate what happened yesterday using common aorist forms.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Yesterday & Time Words"},
            {"kind": "lesson", "caption": "Simple Past Aorist"},
            {"kind": "pronunciation", "caption": "Past-Tense Stress"},
            {"kind": "conversation_challenge", "caption": "What Happened Yesterday"},
            {"kind": "checkpoint", "caption": "Unit 2 Checkpoint"},
        ],
        "items": [
            _item("χθες", "yesterday", "xθes", "Χθες πήγα στο σινεμά.", "Yesterday I went to the cinema."),
            _item("πήγα", "I went", "ˈpiɣa", "Πήγα στην αγορά.", "I went to the market."),
            _item("είδα", "I saw", "ˈiða", "Είδα μια ταινία.", "I saw a movie."),
            _item("μίλησα", "I spoke", "ˈmilisa", "Μίλησα με τη Μαρία.", "I spoke with Maria."),
            _item("γύρισα", "I returned", "ˈʝirisa", "Γύρισα σπίτι αργά.", "I returned home late."),
        ],
        "anchor_el": "Χθες πήγα στην αγορά, είδα τη Μαρία και μετά γύρισα σπίτι.",
        "anchor_en": "Yesterday I went to the market, saw Maria, and then returned home.",
        "grammar_tip": "Aorist tells a completed event: πήγα, είδα, μίλησα, γύρισα.",
        "pronunciation_tip": "Aorist forms often pull stress earlier: γύρισα, μίλησα.",
        "roleplay": "A friend asks what you did yesterday.",
    },
    {
        "id": "A2-U03", "level": "A2", "tone": "gold",
        "eyebrow": "A2 · Everyday Greek", "title": "Future Plans & Invitations",
        "can_do": "Talk about tomorrow, make an invitation, accept, or refuse politely.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Plans & Invitations"},
            {"kind": "lesson", "caption": "Simple Future"},
            {"kind": "sentence_builder", "caption": "θέλω να / πρέπει να"},
            {"kind": "conversation_challenge", "caption": "Make Plans"},
            {"kind": "checkpoint", "caption": "Unit 3 Checkpoint"},
        ],
        "items": [
            _item("αύριο", "tomorrow", "ˈavrio", "Αύριο θα βγω.", "Tomorrow I will go out."),
            _item("θα πάω", "I will go", "θa ˈpao", "Θα πάω για καφέ.", "I will go for coffee."),
            _item("τι λες να", "how about we", "ti les na", "Τι λες να πάμε σινεμά;", "How about we go to the cinema?"),
            _item("δυστυχώς δεν μπορώ", "unfortunately I can't", "ðistiˈxos ðen boˈro", "Δυστυχώς δεν μπορώ σήμερα.", "Unfortunately I can't today."),
            _item("θέλω να", "I want to", "ˈθelo na", "Θέλω να μάθω ελληνικά.", "I want to learn Greek."),
        ],
        "anchor_el": "Αύριο θα πάω για καφέ. Τι λες να έρθεις μαζί μου;",
        "anchor_en": "Tomorrow I will go for coffee. How about coming with me?",
        "grammar_tip": "Future uses θα + verb: θα πάω, θα δω. θέλω να and πρέπει να introduce another verb.",
        "pronunciation_tip": "Keep θα soft and short; do not turn θ into English t.",
        "roleplay": "Invite a friend to coffee tomorrow and respond to their answer.",
    },
    {
        "id": "A2-U04", "level": "A2", "tone": "aegean",
        "eyebrow": "A2 · Everyday Greek", "title": "Travel, Hotel, and Transit",
        "can_do": "Manage tickets, hotel basics, and transport questions.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Travel & Hotel Words"},
            {"kind": "lesson", "caption": "Tickets and Reservations"},
            {"kind": "sentence_builder", "caption": "Object Pronouns"},
            {"kind": "conversation_challenge", "caption": "Hotel Check-in"},
            {"kind": "checkpoint", "caption": "Unit 4 Checkpoint"},
        ],
        "items": [
            _item("κράτηση", "reservation", "ˈkratisi", "Έχω κράτηση στο όνομα Παπαδόπουλος.", "I have a reservation under Papadopoulos."),
            _item("δύο εισιτήρια", "two tickets", "ˈðio isiˈtiria", "Θα ήθελα δύο εισιτήρια.", "I would like two tickets."),
            _item("με επιστροφή", "return", "me episˈtrofi", "Δύο εισιτήρια με επιστροφή.", "Two return tickets."),
            _item("μου δίνετε", "can you give me", "mu ˈðinete", "Μου δίνετε άλλη μία πετσέτα;", "Can you give me another towel?"),
            _item("τι ώρα φεύγει", "what time does it leave", "ti ˈora ˈfevʝi", "Τι ώρα φεύγει το τρένο;", "What time does the train leave?"),
        ],
        "anchor_el": "Έχω κράτηση για τρία βράδια. Μου δίνετε άλλη μία καθαρή πετσέτα;",
        "anchor_en": "I have a reservation for three nights. Can you give me one more clean towel?",
        "grammar_tip": "Object pronouns usually come before the verb: μου δίνετε, τον βλέπω, την έχω.",
        "pronunciation_tip": "Keep the σ/στ/σκ clusters crisp in travel words like εισιτήριο and αποσκευή — don't add an extra vowel.",
        "roleplay": "Check in at a hotel and ask for one extra thing.",
    },
    {
        "id": "A2-U05", "level": "A2", "tone": "terra",
        "eyebrow": "A2 · Everyday Greek", "title": "Shopping, Pharmacy, and Problems",
        "can_do": "Explain a problem, compare options, ask for medicine, and handle returns.",
        "nodes": [
            {"kind": "vocabulary", "caption": "Symptoms & Returns"},
            {"kind": "lesson", "caption": "Comparisons and Genitive"},
            {"kind": "sentence_builder", "caption": "Imperatives in Service Talk"},
            {"kind": "conversation_challenge", "caption": "At the Pharmacy"},
            {"kind": "checkpoint", "caption": "Unit 5 Checkpoint"},
        ],
        "items": [
            _item("πονοκέφαλο", "headache", "ponoˈcefalo", "Έχω δυνατό πονοκέφαλο.", "I have a bad headache."),
            _item("πυρετό", "fever", "pireˈto", "Έχω πυρετό από χθες.", "I have had a fever since yesterday."),
            _item("πιο φθηνό", "cheaper", "pço fθiˈno", "Έχετε κάτι πιο φθηνό;", "Do you have something cheaper?"),
            _item("το χρώμα του", "the color of", "to ˈxroma tu", "Το χρώμα του μπουφάν είναι σκούρο.", "The color of the jacket is dark."),
            _item("πάρτε αυτό", "take this", "ˈparte afˈto", "Πάρτε αυτό το χάπι.", "Take this pill."),
        ],
        "anchor_el": "Έχω πονοκέφαλο και πυρετό από χθες. Έχετε κάτι δυνατό για τον πόνο;",
        "anchor_en": "I have had a headache and fever since yesterday. Do you have something strong for the pain?",
        "grammar_tip": "Use πιο for comparisons. Genitive shows possession: το χρώμα του μπουφάν.",
        "pronunciation_tip": "In πιο, keep the /pço/ glide; avoid adding an extra vowel.",
        "roleplay": "Explain symptoms at a pharmacy and understand the advice.",
    },
    {
        "id": "A2-U06", "level": "A2", "tone": "gold",
        "eyebrow": "A2 · Everyday Greek", "title": "Everyday-Life Challenge",
        "can_do": "Connect routine, past, future, travel, shopping, and pharmacy language.",
        "nodes": [
            {"kind": "review", "caption": "A2 Grammar Review"},
            {"kind": "review", "caption": "A2 Pronunciation Review"},
            {"kind": "conversation_challenge", "caption": "Connected Everyday Story"},
            {"kind": "boss_challenge", "caption": "A2 Everyday-Life Challenge"},
            {"kind": "checkpoint", "caption": "A2 Section Gate"},
        ],
        "items": [
            _item("χθες πήγα", "yesterday I went", "xθes ˈpiɣa", "Χθες πήγα στην αγορά.", "Yesterday I went to the market."),
            _item("αύριο θα πάω", "tomorrow I will go", "ˈavrio θa ˈpao", "Αύριο θα πάω στο φαρμακείο.", "Tomorrow I will go to the pharmacy."),
            _item("μου δίνετε", "can you give me", "mu ˈðinete", "Μου δίνετε ένα εισιτήριο;", "Can you give me a ticket?"),
            _item("πιο άνετο", "more comfortable", "pço ˈaneto", "Το τρένο είναι πιο άνετο.", "The train is more comfortable."),
            _item("πάρτε αυτό", "take this", "ˈparte afˈto", "Πάρτε αυτό μετά το φαγητό.", "Take this after food."),
        ],
        "anchor_el": "Χθες πήγα στο κέντρο, αύριο θα πάω στο φαρμακείο, και τώρα χρειάζομαι ένα εισιτήριο.",
        "anchor_en": "Yesterday I went downtown, tomorrow I will go to the pharmacy, and now I need a ticket.",
        "grammar_tip": "This gate mixes aorist, future, object pronouns, genitive, comparisons, and imperatives.",
        "pronunciation_tip": "At A2, the goal is clean sentence rhythm, not isolated-word perfection.",
        "roleplay": "A connected challenge across travel, shopping, health, plans, and a past event.",
    },
]


def get_unit(unit_id: str) -> dict | None:
    for unit in PATH_UNITS:
        if unit["id"] == unit_id:
            return unit
    return None


def _node_index(node_key: str, unit_id: str) -> int:
    prefix = f"{unit_id}-"
    if str(node_key or "").startswith(prefix):
        try:
            return int(str(node_key)[len(prefix):])
        except ValueError:
            return 0
    return 0


def get_node_spec(node_key: str, unit_id: str, kind: str = "", caption: str = "") -> dict | None:
    unit = get_unit(unit_id)
    if not unit:
        return None
    idx = _node_index(node_key, unit_id)
    nodes = unit.get("nodes") or []
    node = dict(nodes[idx] if 0 <= idx < len(nodes) else {})
    if kind:
        node["kind"] = kind
    if caption:
        node["caption"] = caption
    return {"unit": unit, "node": node, "index": idx}


def is_curated_node(node_key: str, unit_id: str = "") -> bool:
    if unit_id and get_unit(unit_id):
        return True
    for unit in PATH_UNITS:
        if str(node_key or "").startswith(f"{unit['id']}-"):
            return True
    return False


def curated_exercises_fresh(exercises: list | None) -> bool:
    return any(
        isinstance(e, dict) and e.get("_curated_generation_version") == CURATED_EXERCISE_VERSION
        for e in (exercises or [])
    )


def _rotate(items: list[dict], offset: int) -> list[dict]:
    if not items:
        return []
    offset = offset % len(items)
    return [*items[offset:], *items[:offset]]


def _choices(answer: str, candidates: list[str], fallback: list[str]) -> list[str]:
    out = [answer]
    for c in [*candidates, *fallback]:
        if c and c not in out:
            out.append(c)
        if len(out) >= 4:
            break
    return out


def _blank_prompt(sentence: str, answer: str) -> str:
    if answer and sentence:
        idx = sentence.lower().find(answer.lower())
        if idx != -1:
            return sentence[:idx] + "_____" + sentence[idx + len(answer):]
    return f"_____ — {sentence}"


def _match_pairs(items: list[dict]) -> dict:
    return {
        "type": "match_pairs",
        "prompt": "Match the Greek to the meaning",
        "pairs": [{"greek": it["greek"], "english": it["english"]} for it in items[:5]],
    }


def _item_at(items: list[dict], index: int) -> dict:
    return items[index % len(items)]


def _reading_card(unit: dict, items: list[dict], *, limit: int = 5) -> str:
    lines = [f"{it['greek']} = {it['english']}" for it in items[:limit]]
    return f"{unit['title']} mini-card: " + " · ".join(lines)


def _scenario_for(unit: dict, idx: int) -> str:
    scenarios = {
        "A1-U02": ["café counter", "bakery window", "beach kiosk", "busy takeaway counter", "quiet neighborhood café"],
        "A1-U03": ["fruit stall", "bakery", "corner kiosk", "small market", "cash desk"],
        "A1-U04": ["metro exit", "museum street", "pharmacy corner", "taxi stop", "bus stop"],
        "A1-U05": ["language meetup", "coworker break", "host-family breakfast", "classroom chat", "neighbor small talk"],
        "A1-U06": ["survival day", "mixed café and street errand", "market plus small talk", "lost tourist day", "A1 graduation route"],
        "A2-U01": ["weekday catch-up", "morning routine chat", "coworker break", "classroom chat", "daily-life talk"],
        "A2-U02": ["weekend recap", "after-trip chat", "story over coffee", "catch-up call", "yesterday recap"],
        "A2-U03": ["plan-making chat", "invitation over coffee", "weekend-plans talk", "phone invite", "let's-meet chat"],
        "A2-U04": ["hotel check-in", "train-station desk", "ticket counter", "reception desk", "transit help desk"],
        "A2-U05": ["pharmacy counter", "doctor's visit", "shop return desk", "chemist counter", "help desk"],
        "A2-U06": ["everyday-errands day", "mixed city day", "travel-and-shop day", "survival recap", "A2 graduation route"],
    }
    pool = scenarios.get(unit["id"], ["everyday exchange", "quick errand", "short conversation"])
    return pool[idx % len(pool)]


def _dialogue_opener(unit: dict) -> tuple[str, str]:
    # ponytail: a per-unit Greek opener so the cloze reads as a real exchange,
    # not a café "Παρακαλώ;" pasted onto every topic. Falls back to a neutral cue.
    openers = {
        "A1-U02": ("Σερβιτόρος", "Καλημέρα! Τι θα θέλατε;"),
        "A1-U03": ("Πωλητής", "Καλημέρα! Τι ψάχνετε;"),
        "A1-U04": ("Περαστικός", "Ναι; Πώς μπορώ να βοηθήσω;"),
        "A1-U05": ("Φίλος", "Πες μου για την οικογένειά σου."),
        "A1-U06": ("Σερβιτόρος", "Καλημέρα! Πείτε μου."),
        "A2-U01": ("Συμμαθητής", "Πώς είναι μια συνηθισμένη μέρα σου;"),
        "A2-U02": ("Φίλος", "Τι έκανες χθες;"),
        "A2-U03": ("Φίλος", "Τι κάνεις αύριο;"),
        "A2-U04": ("Υπάλληλος", "Καλησπέρα! Πώς μπορώ να βοηθήσω;"),
        "A2-U05": ("Φαρμακοποιός", "Καλημέρα! Πείτε μου, τι συμβαίνει;"),
        "A2-U06": ("Φίλος", "Λοιπόν, πες μου."),
    }
    return openers.get(unit["id"], ("Συνομιλητής", "Ναι; Πες μου."))


def _pron_concept_quiz(unit: dict) -> dict | None:
    # ponytail: the curated pronunciation node showed the tip in a "learn" card but
    # never tested the named rule (καπτιον says "αυ/ευ & Stress" yet nothing taught it).
    # One per-unit choose_meaning makes the concept explicit and gradeable, even with the
    # LLM offline. Keyed by unit id; units without an entry just skip it.
    quizzes = {
        "A1-U03": {  # αυ/ευ & Stress
            "greek": "αυτό / ευχαριστώ",
            "prompt": "How is αυ pronounced in αυτό, and ευ in ευχαριστώ?",
            "answer": "/af/ and /ef/ — before a voiceless sound",
            "choices": ["/af/ and /ef/ — before a voiceless sound",
                        "/av/ and /ev/ — always",
                        "two clear vowels, /a-u/ and /e-u/",
                        "long /aː/ and /eː/"],
            "feedback": "αυ/ευ = /af, ef/ before a voiceless sound (αυτό, ευχαριστώ) but "
                        "/av, ev/ before a voiced one (αύριο, Εύα).",
        },
        "A1-U04": {  # στρ/μπ Clusters
            "greek": "στρίψτε",
            "prompt": "How do you pronounce the στρ cluster in στρίψτε?",
            "answer": "one tight /str/ — no extra vowel",
            "choices": ["one tight /str/ — no extra vowel",
                        "/sti-r/ with a helping vowel",
                        "drop the σ → /tr/",
                        "/sθr/ with a 'th'"],
            "feedback": "Keep στρ (and μπ→/b/, ντ→/d/) as clean clusters — don't insert a "
                        "vowel like 'στιρ'.",
        },
        "A2-U02": {  # Past-Tense Stress
            "greek": "γύρισα",
            "prompt": "Where does the stress fall in the aorist γύρισα ('I returned')?",
            "answer": "ΓΥ-ρι-σα — pulled back to the third-from-last",
            "choices": ["ΓΥ-ρι-σα — pulled back to the third-from-last",
                        "γυ-ΡΙ-σα", "γυ-ρι-ΣΑ",
                        "same syllable as the present tense"],
            "feedback": "Aorist forms take recessive stress on the antepenult: γύρισα, μίλησα, "
                        "έγραψα.",
        },
    }
    q = quizzes.get(unit["id"])
    if not q:
        return None
    return {
        "type": "choose_meaning",
        "greek": q["greek"],
        "english": unit["pronunciation_tip"],
        "prompt": q["prompt"],
        "answer": q["answer"],
        "choices": q["choices"],
        "feedback": q["feedback"],
        "audio": True,
    }


def _listen_item(item: dict, choices: list[str], fallback: list[str], prompt: str) -> dict:
    return {
        "type": "listening_comprehension",
        "greek": item["greek"],
        "english": item["english"],
        "ipa": item.get("ipa", ""),
        "prompt": prompt,
        "answer": item["english"],
        "choices": _choices(item["english"], choices, fallback),
        "audio": True,
        "modality": "listen",
    }


def _dictation_item(item: dict, prompt: str) -> dict:
    return {
        "type": "dictation",
        "greek": item["greek"],
        "english": item["english"],
        "ipa": item.get("ipa", ""),
        "prompt": prompt,
        "answer": item["greek"],
        "audio": True,
    }


def _metadata(exercises: list[dict], unit: dict, idx: int) -> list[dict]:
    for order, ex in enumerate(exercises, start=1):
        ex["_curated_generation_version"] = CURATED_EXERCISE_VERSION
        ex["curated_level"] = unit["level"]
        ex["curated_unit_id"] = unit["id"]
        ex["curated_order"] = order
        ex.setdefault("concept_tag", f"{unit['level'].lower()}.{unit['id'].lower()}.{idx}")
        ex.setdefault("surface_frame", f"{unit['id']}-{idx}-{order}-{ex.get('type', 'item')}")
    return exercises


def curated_node_exercises(node_key: str, kind: str, caption: str, curriculum: dict | None,
                           unit_id: str = "", shape: str | None = None) -> list[dict] | None:
    """Return a complete authored exercise set for an A1/A2 node.

    From A1-U02 onward, node bodies vary by node kind so neighboring lessons
    practice the same concepts through different surfaces instead of repeating
    the same worksheet shell.
    """
    spec = get_node_spec(node_key, unit_id, kind, caption)
    if not spec:
        return None
    unit, node, idx = spec["unit"], spec["node"], spec["index"]
    items = _rotate(unit["items"], idx)
    if len(items) < 3:
        return None

    target, second, third = items[0], items[1], items[2]
    fourth, fifth = _item_at(items, 3), _item_at(items, 4)
    greek_choices = [it["greek"] for it in items[1:]]
    english_choices = [it["english"] for it in items[1:]]
    fallback_en = ["hello", "I want", "where is", "yesterday", "tomorrow", "the bill", "for here"]
    fallback_el = ["γεια", "θέλω", "πού είναι", "χθες", "αύριο", "τον λογαριασμό", "για εδώ"]
    anchor_el = unit["anchor_el"]
    anchor_en = unit["anchor_en"]
    roleplay = unit["roleplay"]
    scenario = _scenario_for(unit, idx)
    opener_who, opener_el = _dialogue_opener(unit)
    reading_card = _reading_card(unit, items)
    kind_name = node.get("kind") or kind

    reply_el = target.get("example_el") or anchor_el
    reply_en = target.get("example_en") or anchor_en
    reply_stem = _blank_prompt(reply_el, target["greek"])

    if kind_name == "vocabulary":
        exercises = [
            {
                "type": "learn",
                "greek": reading_card,
                "english": f"New words for {scenario}",
                "level": unit["level"],
                "feedback": f"{unit['can_do']} Learn the words before you practise.",
            },
            {
                "type": "warmup_recognition",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": f"Spot the phrase you would use in a {scenario}: {target['english']}",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "picture_choice",
                "greek": second["greek"],
                "english": second["english"],
                "prompt": f"Pick the Greek for: {second['english']}",
                "answer": second["greek"],
                "choices": _choices(second["greek"], greek_choices, fallback_el),
            },
            {
                "type": "choose_meaning",
                "greek": third["greek"],
                "english": third["english"],
                "prompt": f"What does this word mean? {third['greek']}",
                "answer": third["english"],
                "choices": _choices(third["english"], english_choices, fallback_en),
                "audio": True,
            },
            {
                "type": "choose_word",
                "greek": fourth["greek"],
                "english": fourth["english"],
                "prompt": f"Choose the Greek for: {fourth['english']}",
                "answer": fourth["greek"],
                "choices": _choices(fourth["greek"], greek_choices, fallback_el),
                "audio": True,
            },
            _match_pairs(items),
            _listen_item(fifth, english_choices, fallback_en, f"Listen for the {scenario} item and choose its meaning"),
            _dictation_item(second, f"Type the {second['english']} phrase you hear"),
            {
                "type": "comprehension",
                "greek": reading_card,
                "prompt": f"Read the mini-card. Which Greek line means '{target['english']}'?",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "fill_blank",
                "greek": fourth["greek"],
                "english": fourth["english"],
                "prompt": _blank_prompt(fourth.get("example_el") or anchor_el, fourth["greek"]),
                "prompt_en": fourth.get("example_en") or anchor_en,
                "answer": fourth["greek"],
                "choices": _choices(fourth["greek"], greek_choices, fallback_el),
            },
        ]
    elif kind_name == "lesson":
        exercises = [
            {
                "type": "learn",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "feedback": f"{unit['grammar_tip']} Scenario: {scenario}.",
            },
            {
                "type": "story",
                "greek": f"{scenario}: {anchor_el}",
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Read the {scenario} exchange first.",
            },
            {
                "type": "comprehension",
                "greek": reading_card,
                "prompt": f"In this {scenario}, which phrase completes the main task?",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "dialogue_cloze",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": f"{roleplay} You want to say '{reply_en}'. Complete your reply: {reply_stem}",
                "prompt_en": reply_en,
                "scenario": roleplay,
                "turns": [{"speaker": opener_who, "text": opener_el}, {"speaker": "You", "text": reply_stem}],
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "fill_blank",
                "greek": second["greek"],
                "english": second["english"],
                "prompt": _blank_prompt(second.get("example_el") or anchor_el, second["greek"]),
                "prompt_en": second.get("example_en") or anchor_en,
                "answer": second["greek"],
                "choices": _choices(second["greek"], greek_choices, fallback_el),
            },
            {
                "type": "choose_word",
                "greek": third["greek"],
                "english": third["english"],
                "prompt": f"Follow-up in the {scenario}: choose '{third['english']}'",
                "answer": third["greek"],
                "choices": _choices(third["greek"], greek_choices, fallback_el),
            },
            _listen_item(fourth, english_choices, fallback_en, f"Listen to the {scenario} follow-up"),
            _dictation_item(target, f"Type the key {scenario} line you hear"),
            {
                "type": "speak",
                "greek": target.get("example_el") or anchor_el,
                "english": target.get("example_en") or anchor_en,
                "ipa": target.get("ipa", ""),
                "level": unit["level"],
                "prompt": f"Say your own {scenario} request naturally",
            },
            {
                "type": "shadow",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Shadow the model line for the {scenario}",
            },
        ]
    elif kind_name == "sentence_builder":
        exercises = [
            {
                "type": "learn",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "feedback": f"Build the sentence pieces. {unit['grammar_tip']}",
            },
            {
                "type": "fill_blank",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": _blank_prompt(target.get("example_el") or anchor_el, target["greek"]),
                "prompt_en": target.get("example_en") or anchor_en,
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "fill_blank",
                "greek": second["greek"],
                "english": second["english"],
                "prompt": _blank_prompt(second.get("example_el") or anchor_el, second["greek"]),
                "prompt_en": second.get("example_en") or anchor_en,
                "answer": second["greek"],
                "choices": _choices(second["greek"], greek_choices, fallback_el),
            },
            {
                "type": "dialogue_cloze",
                "greek": third["greek"],
                "english": third["english"],
                "prompt": f"{scenario}: build the missing phrase for '{third['english']}'. {_blank_prompt(third.get('example_el') or anchor_el, third['greek'])}",
                "scenario": scenario,
                "answer": third["greek"],
                "choices": _choices(third["greek"], greek_choices, fallback_el),
            },
            {
                "type": "choose_word",
                "greek": fourth["greek"],
                "english": fourth["english"],
                "prompt": f"Choose the phrase that fits this sentence-builder cue: {fourth['english']}",
                "answer": fourth["greek"],
                "choices": _choices(fourth["greek"], greek_choices, fallback_el),
            },
            {
                "type": "comprehension",
                "greek": reading_card,
                "prompt": f"Which sentence piece fits a {scenario}?",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            _dictation_item(second, f"Type the sentence piece for '{second['english']}'"),
            _match_pairs(items),
            {
                "type": "speak",
                "greek": target.get("example_el") or anchor_el,
                "english": target.get("example_en") or anchor_en,
                "ipa": target.get("ipa", ""),
                "level": unit["level"],
                "prompt": f"Say a new {scenario} sentence using {target['greek']}",
            },
            {
                "type": "shadow",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Shadow the complete built sentence for {scenario}",
            },
        ]
    elif kind_name == "pronunciation":
        concept_quiz = _pron_concept_quiz(unit)
        exercises = [
            {
                "type": "learn",
                "greek": target["greek"],
                "english": target["english"],
                "ipa": target.get("ipa", ""),
                "level": unit["level"],
                "feedback": unit["pronunciation_tip"],
            },
            *([concept_quiz] if concept_quiz else []),
            {
                "type": "warmup_recognition",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": f"Find the word with the target sound: {target['english']}",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            _listen_item(second, english_choices, fallback_en, f"Listen for the target sound in {scenario}"),
            _dictation_item(third, f"Type the phrase with the target sound"),
            {
                "type": "repeat",
                "greek": target["greek"],
                "english": target["english"],
                "ipa": target.get("ipa", ""),
                "prompt": f"Repeat the target word: {target['greek']}",
            },
            # Second word-level repeat dropped: the concept quiz above earns its slot under
            # the 10-item cap, and shadow below already drills the phrase aloud.
            {
                "type": "shadow",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Shadow the full phrase with natural rhythm",
            },
            {
                "type": "speak",
                "greek": fourth.get("example_el") or anchor_el,
                "english": fourth.get("example_en") or anchor_en,
                "ipa": fourth.get("ipa", ""),
                "level": unit["level"],
                "prompt": f"Say a short {scenario} line with the target sound",
            },
            {
                "type": "fill_blank",
                "greek": fourth["greek"],
                "english": fourth["english"],
                "prompt": _blank_prompt(fourth.get("example_el") or anchor_el, fourth["greek"]),
                "prompt_en": fourth.get("example_en") or anchor_en,
                "answer": fourth["greek"],
                "choices": _choices(fourth["greek"], greek_choices, fallback_el),
            },
            _match_pairs(items),
        ]
    elif kind_name in {"conversation_challenge", "boss_challenge"}:
        second_stem = _blank_prompt(second.get("example_el") or anchor_el, second["greek"])
        exercises = [
            {
                "type": "story",
                "greek": f"{scenario}: {anchor_el}",
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Follow the roleplay setup: {roleplay}",
            },
            {
                "type": "comprehension",
                "greek": reading_card,
                "prompt": f"What is the best first line for this {scenario}?",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "dialogue_cloze",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": f"{roleplay} Complete your first reply: {reply_stem}",
                "scenario": roleplay,
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "dialogue_cloze",
                "greek": second["greek"],
                "english": second["english"],
                "prompt": f"The coach asks a follow-up in the {scenario}. Complete: {second_stem}",
                "scenario": scenario,
                "answer": second["greek"],
                "choices": _choices(second["greek"], greek_choices, fallback_el),
            },
            _listen_item(third, english_choices, fallback_en, f"Listen to the coach's {scenario} follow-up"),
            {
                "type": "fill_blank",
                "greek": fourth["greek"],
                "english": fourth["english"],
                "prompt": _blank_prompt(fourth.get("example_el") or anchor_el, fourth["greek"]),
                "prompt_en": fourth.get("example_en") or anchor_en,
                "answer": fourth["greek"],
                "choices": _choices(fourth["greek"], greek_choices, fallback_el),
            },
            {
                "type": "speak",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Speak the full {scenario} response naturally",
            },
            {
                "type": "shadow",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Shadow the model before your live {scenario} roleplay",
            },
            {
                "type": "choose_meaning",
                "greek": fifth["greek"],
                "english": fifth["english"],
                "prompt": f"During the roleplay, what does this line mean? {fifth['greek']}",
                "answer": fifth["english"],
                "choices": _choices(fifth["english"], english_choices, fallback_en),
                "audio": True,
            },
            _match_pairs(items),
        ]
    else:
        exercises = [
            {
                "type": "learn",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "feedback": f"Mixed review for {unit['title']}. {unit['grammar_tip']}",
            },
            {
                "type": "choose_meaning",
                "greek": target["greek"],
                "english": target["english"],
                "prompt": f"Checkpoint meaning: {target['greek']}",
                "answer": target["english"],
                "choices": _choices(target["english"], english_choices, fallback_en),
                "audio": True,
            },
            {
                "type": "choose_word",
                "greek": second["greek"],
                "english": second["english"],
                "prompt": f"Checkpoint production cue: {second['english']}",
                "answer": second["greek"],
                "choices": _choices(second["greek"], greek_choices, fallback_el),
                "audio": True,
            },
            {
                "type": "fill_blank",
                "greek": third["greek"],
                "english": third["english"],
                "prompt": _blank_prompt(third.get("example_el") or anchor_el, third["greek"]),
                "prompt_en": third.get("example_en") or anchor_en,
                "answer": third["greek"],
                "choices": _choices(third["greek"], greek_choices, fallback_el),
            },
            _listen_item(fourth, english_choices, fallback_en, f"Checkpoint listening for {unit['title']}"),
            _dictation_item(fifth, f"Checkpoint dictation for {fifth['english']}"),
            _match_pairs(items),
            {
                "type": "comprehension",
                "greek": reading_card,
                "prompt": f"Checkpoint reading: choose the phrase for '{target['english']}'",
                "answer": target["greek"],
                "choices": _choices(target["greek"], greek_choices, fallback_el),
            },
            {
                "type": "speak",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Checkpoint speaking: handle the {scenario}",
            },
            {
                "type": "shadow",
                "greek": anchor_el,
                "english": anchor_en,
                "level": unit["level"],
                "prompt": f"Checkpoint shadowing for {unit['title']}",
            },
        ]

    return _metadata(exercises[:10], unit, idx)
