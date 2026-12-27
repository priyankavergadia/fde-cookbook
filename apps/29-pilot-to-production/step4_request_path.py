"""Step 4, request path: sign-on, wave flag, home region, filtered search, cited answer.

    SSO attributes ─► wave flag ─► region router ─► [region: index + model + logs]
                         │ not yet                        │ counts only
                     old help page                     dashboard
"""
from dataclasses import dataclass

from common.llm import ModelDown, complete
from step1_clarify import REGIONS
from step3_data import DOCS, TODAY

SYSTEM = ("Answer in the employee's language, only from the policy given, and cite its id in "
          "square brackets.")
OLD_HELP_PAGE = "Please use the help page: intranet/help"


@dataclass
class Reply:
    text: str
    doc: str = ""
    region: str = ""
    ticket: str = ""          # reason, if one was opened with the service desk


class Region:
    """One deployment: its own documents, versions, kill switch and logs."""

    def __init__(self, name):
        self.name = name
        self.docs = [d for d in DOCS if REGIONS[d.country] == name]
        self.versions = ["v1"]
        self.on = True
        self.log = []

    def release(self, version):
        self.versions.append(version)

    def roll_back(self):
        if len(self.versions) > 1:
            self.versions.pop()


class Service:
    def __init__(self):
        self.regions = {name: Region(name) for name in sorted(set(REGIONS.values()))}
        self.live_waves = set()                  # (country, site) pairs the flag allows

    def ask(self, user, topic, today=TODAY, model=None) -> Reply:
        if not user.country or user.country not in REGIONS:
            return Reply("I can't tell which country's policy applies to you. I've opened a ticket.",
                         ticket="missing country attribute")          # never default to HQ
        if (user.country, user.site) not in self.live_waves:
            return Reply(OLD_HELP_PAGE)
        region = self.regions[REGIONS[user.country]]
        if not region.on:
            return Reply(OLD_HELP_PAGE, region=region.name)
        found = search(region, user, topic, today)
        region.log.append({"user": user.id, "site": user.site, "topic": topic})
        if not found:
            return Reply("I have no current policy on that for you. I've opened a ticket.",
                         region=region.name, ticket=f"missing document: {user.country} {topic}")
        doc = found[0]
        try:
            text = (model or answer_from)(doc, topic)
        except ModelDown:
            return Reply(OLD_HELP_PAGE, region=region.name, ticket="model unavailable")
        if f"[{doc.id}]" not in text:
            return Reply(OLD_HELP_PAGE, region=region.name, ticket="answer had no source")
        return Reply(text, doc.id, region.name)


def search(region, user, topic, today) -> list:
    """Country, group and review date are filters on the search, applied before matching."""
    allowed = [d for d in region.docs
               if d.country == user.country
               and d.group in ("all", user.group)
               and d.review_by >= today]
    return [d for d in allowed if d.topic == topic]


def answer_from(doc, topic) -> str:
    return complete(f"Policy [{doc.id}] ({doc.language}): {doc.text}\nQuestion about: {topic}",
                    system=SYSTEM, offline=lambda _: f"{doc.text} [{doc.id}]")
