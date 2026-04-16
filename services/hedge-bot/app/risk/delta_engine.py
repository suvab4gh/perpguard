from math import sqrt


def compute_delta(lp_amount: float, price: float) -> float:
    if lp_amount <= 0 or price <= 0:
        return 0.0
    return lp_amount / sqrt(price)


def compute_drift(target_hedge: float, current_hedge: float) -> float:
    if target_hedge == 0:
        return 0.0
    return abs(current_hedge - target_hedge) / abs(target_hedge)
