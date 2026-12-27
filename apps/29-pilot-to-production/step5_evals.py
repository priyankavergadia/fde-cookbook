"""Step 5, evals: quality per language, return rate, and two checks that must find nothing."""
from step3_data import DOCS, User, telemetry
from step4_request_path import Service

# (country, group, topic, document that holds the answer). A real set has 200 per language.
QUESTIONS = {
    "en": [("US", "office", "parental leave", "US-LEAVE")],
    "fr": [("FR", "office", "parental leave", "FR-LEAVE")],
    "de": [("DE", "plant", "overtime", "DE-OT")],
    "ja": [("JP", "office", "parental leave", "JP-LEAVE")],
    "pt": [("BR", "office", "parental leave", "BR-LEAVE")],
}
MAX_GAP_BEHIND_ENGLISH = 0.05


def wrong_country(user, reply) -> bool:
    """Deterministic: the cited document must match the asker's country and group."""
    if not reply.doc:
        return False
    doc = next(d for d in DOCS if d.id == reply.doc)
    return doc.country != user.country or doc.group not in ("all", user.group)


def quality_by_language(service) -> tuple:
    scores, wrong = {}, 0
    for language, cases in QUESTIONS.items():
        right = 0
        for country, group, topic, expected in cases:
            user = User("eval", country, group, "eval")
            service.live_waves.add((country, "eval"))
            reply = service.ask(user, topic)
            right += reply.doc == expected
            wrong += wrong_country(user, reply)
        scores[language] = right / len(cases)
    return scores, wrong


def week4_return(first_week: set, week_four: set) -> float:
    return len(first_week & week_four) / len(first_week)


def names_in_telemetry(events) -> int:
    ids = {e["user"] for e in events}
    return sum(str(value) in ids for row in telemetry(events) for value in row.values())


def run_evals(service=None) -> dict:
    service = service or Service()
    scores, wrong = quality_by_language(service)
    events = [{"user": f"emp-{i}", "site": "lyon", "topic": "overtime"} for i in range(12)]
    leaked = names_in_telemetry(events)
    behind = [lang for lang, s in scores.items() if scores["en"] - s > MAX_GAP_BEHIND_ENGLISH]
    return {"languages_behind": behind, "wrong_country_answers": wrong, "names_in_telemetry": leaked,
            "release": not behind and wrong == 0 and leaked == 0}
