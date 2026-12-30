from payment.domain.settlement import Settlement


def collect(settlement: Settlement) -> None:
    settlement.accepted = True
