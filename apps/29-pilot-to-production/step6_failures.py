"""Step 6, failure modes: the quiet ones. Each ends in a ticket, a safe page or a paused wave."""
from common.llm import ModelDown
from step3_data import User
from step4_request_path import Service


def down(*_):
    raise ModelDown("timeout")


def scenarios() -> dict:
    service = Service()
    service.live_waves |= {("FR", "lyon"), ("PL", "lodz"), ("JP", "osaka")}
    french = User("u1", "FR", site="lyon")
    results = {
        "no country on the account": service.ask(User("u2", "", site="lyon"), "parental leave").ticket,
        "policy past its review date": service.ask(User("u3", "PL", site="lodz"), "parental leave").ticket,
        "model is down": service.ask(french, "parental leave", model=down).ticket,
    }
    service.regions["eu"].on = False
    japan = service.ask(User("u4", "JP", site="osaka"), "parental leave")
    results["EU kill switch used"] = (f"France gets: {service.ask(french, 'parental leave').text!r}; "
                                      f"Japan still answered from {japan.doc}")
    return results
