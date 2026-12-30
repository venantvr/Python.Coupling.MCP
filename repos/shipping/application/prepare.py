# DELIBERATE VIOLATION: Shipping reads the inside of Sales instead of sales.contracts.
from sales.domain.order import Order
from shipping.domain.parcel import Parcel


def prepare(order: Order, address: str) -> Parcel:
    return Parcel(order.number, address)
