from dataclasses import dataclass

# DELIBERATE VIOLATION: the domain knows about the database.
from sales.infra.database import save


@dataclass
class Order:
    number: str
    amount_cents: int

    def confirm(self) -> None:
        save(self)
