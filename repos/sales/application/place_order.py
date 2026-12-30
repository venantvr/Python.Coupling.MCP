from sales.domain.order import Order


def place_order(number: str, amount_cents: int) -> Order:
    order = Order(number, amount_cents)
    order.confirm()
    return order
