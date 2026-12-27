"""Step 1, clarify: what the workflow may read, what it may write, who must say yes."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirements:
    users: str = "40 customer service reps keying purchase orders into an old ERP"
    task: str = "Read a purchase order, draft the sales order, write it back once approved"
    system_of_record: str = "the ERP: it wins every disagreement"
    writes: tuple = ("new sales order",)          # nothing else, ever
    rep_approves_every_write: bool = True
    we_hold_erp_passwords: bool = False
    out_of_scope: tuple = ("price changes", "credit releases", "invoicing")


REQUIREMENTS = Requirements()

# The signed-off list of what may leave the customer's network.
ALLOWED_COLUMNS = {"item", "description", "price", "stock", "customer", "credit",
                   "customer_po", "order_number", "order_date"}
