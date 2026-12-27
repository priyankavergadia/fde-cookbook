"""Step 3, data: documents per country and group, identity from sign-on, counts-only telemetry."""
import datetime
from collections import Counter
from dataclasses import dataclass

TODAY = datetime.date(2027, 1, 15)
NEXT_YEAR, LAST_MONTH = datetime.date(2028, 1, 1), datetime.date(2026, 12, 1)
MIN_GROUP = 10


@dataclass(frozen=True)
class Doc:
    id: str
    country: str
    group: str            # "all", or an employee group such as "plant"
    language: str         # the language it was written in
    topic: str
    text: str
    owner: str
    review_by: datetime.date = NEXT_YEAR


DOCS = [
    Doc("US-LEAVE", "US", "all", "en", "parental leave", "Parental leave is 12 weeks.", "us-hr"),
    Doc("FR-LEAVE", "FR", "all", "fr", "parental leave", "Le congé parental est de 16 semaines.", "fr-hr"),
    Doc("DE-OT", "DE", "plant", "de", "overtime", "Überstunden werden mit 25 % vergütet.", "de-hr"),
    Doc("JP-LEAVE", "JP", "all", "ja", "parental leave", "育児休業は52週間です。", "jp-hr"),
    Doc("PL-LEAVE", "PL", "all", "pl", "parental leave", "Urlop rodzicielski trwa 41 tygodni.", "pl-hr",
        review_by=LAST_MONTH),
    Doc("BR-LEAVE", "BR", "all", "pt", "parental leave", "A licença parental é de 17 semanas.", "br-hr"),
]


@dataclass(frozen=True)
class User:
    """Attributes as single sign-on supplies them. They are sometimes missing."""
    id: str
    country: str
    group: str = "office"
    site: str = "hq"


def missing_country_by_site(users) -> Counter:
    """Count the gaps before a wave, not after."""
    return Counter(u.site for u in users if not u.country)


def telemetry(events) -> list:
    """Counts per site and topic. Who asked is used to size the group, then thrown away."""
    people, questions = {}, Counter()
    for e in events:
        people.setdefault(e["site"], set()).add(e["user"])
        questions[(e["site"], e["topic"])] += 1
    return [{"site": site, "topic": topic, "questions": n}
            for (site, topic), n in sorted(questions.items())
            if len(people[site]) >= MIN_GROUP]
