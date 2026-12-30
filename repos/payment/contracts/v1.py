from dataclasses import dataclass


@dataclass(frozen=True)
class SettlementRequest:
    reference: str
    amount_cents: int
