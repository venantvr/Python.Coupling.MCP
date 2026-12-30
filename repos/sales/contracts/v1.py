from dataclasses import dataclass


@dataclass(frozen=True)
class OrderToShip:
    number: str
    address: str
