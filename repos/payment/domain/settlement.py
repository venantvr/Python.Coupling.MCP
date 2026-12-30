from dataclasses import dataclass


@dataclass
class Settlement:
    reference: str
    amount_cents: int
    accepted: bool = False
