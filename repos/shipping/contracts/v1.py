from dataclasses import dataclass


@dataclass(frozen=True)
class ParcelShipped:
    order_number: str
    tracking: str
