def fare_cents(zones):
    if type(zones) is not int or zones <= 0:
        raise ValueError("zones")
    return min(750, 125 * zones)
