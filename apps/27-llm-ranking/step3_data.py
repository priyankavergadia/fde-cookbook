"""Step 3, data: listings, a profile with proxies removed, and a teacher's grades. All made up."""
from dataclasses import dataclass

from common.llm import complete
from step1_clarify import MODEL_FIELDS


@dataclass(frozen=True)
class Job:
    id: str
    employer: str
    title: str
    text: str
    city: str = "Leeds"
    remote: bool = False
    country: str = "UK"           # the seeker needs the right to work here
    age_days: int = 10
    applicants: int = 20
    expired: bool = False


SEEKER = {
    "name": "Jordan Example", "pronoun": "she", "age": 47, "graduation_year": 2001,
    "address": "1 Sample Road", "photo": "face.jpg",
    "title": "platform engineer", "skills": "kubernetes linux terraform ran a data centre",
    "years_experience": 9,
    # used by filters in code, never shown to a model
    "city": "Leeds", "work_rights": ("UK",),
}

JOBS = [
    Job("J1", "Acme", "Platform engineer", "kubernetes terraform linux platform on call"),
    Job("J2", "Acme", "Site reliability engineer", "kubernetes linux incident response"),
    Job("J3", "Acme", "DevOps engineer", "terraform linux pipelines kubernetes"),
    Job("J4", "Acme", "Cloud engineer", "kubernetes terraform cloud networking"),
    Job("J5", "Bolt", "Infrastructure engineer", "bare metal linux servers racking hardware", remote=True),
    Job("J6", "Cedar", "Linux administrator", "linux servers patching", age_days=1),
    Job("J7", "Dune", "Platform lead", "kubernetes platform team lead", applicants=900),
    Job("J8", "Elm", "Platform engineer", "kubernetes terraform linux", city="Austin", country="US"),
    Job("J9", "Fir", "Platform engineer", "kubernetes terraform linux", city="London"),
    Job("J10", "Gale", "Platform engineer", "kubernetes linux", expired=True),
    Job("J11", "Hill", "Pastry chef", "baking laminated dough early shifts"),
    Job("J12", "Iris", "Build engineer", "linux build tooling", age_days=1),
]


def model_view(profile: dict) -> dict:
    """An allow-list: a new field in the profile stays hidden until someone adds it."""
    return {key: profile[key] for key in MODEL_FIELDS if key in profile}


def job_card(job: Job, max_words: int = 12) -> str:
    """The short version, written once when the job is posted."""
    return " ".join(f"{job.title} {job.text}".lower().split()[:max_words])


def teacher_grade(profile: dict, job: Job) -> float:
    """The big model grades pairs offline. It never serves a search."""
    view = model_view(profile)

    def offline(_prompt):
        mine, theirs = set(view["skills"].split()), set(job_card(job).split())
        return str(round(min(1.0, len(mine & theirs) / 3), 2))
    prompt = f"Seeker: {view}\nJob: {job.text}\nHow well does this fit, 0 to 1? Number only."
    return float(complete(prompt, system="You grade job fit against stated requirements.",
                          offline=offline))


def training_target(teacher: float, employer_replied=None, teacher_weight: float = 0.5) -> float:
    """What a student model learns: teacher for coverage, real outcomes for truth."""
    if employer_replied is None:                 # never shown, so only the teacher knows
        return teacher
    return teacher_weight * teacher + (1 - teacher_weight) * float(employer_replied)
