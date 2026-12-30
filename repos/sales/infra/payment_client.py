"""The example to follow: the adapter (ACL) talks to Payment's public contract and translates."""
from payment.contracts.v1 import SettlementRequest
from sales.domain.order import Order


def to_payment(order: Order) -> SettlementRequest:
    return SettlementRequest(reference=order.number, amount_cents=order.amount_cents)
