from dataclasses import dataclass


@dataclass
class Parcel:
    order_number: str
    address: str
