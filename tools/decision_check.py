"""Check a proposed pilot against independently documented conditions."""


def pilot_fits(trials, hours_each, capacity, cost, limit, *, authorised, location_verified):
    values = trials, hours_each, capacity, cost, limit
    if any(type(value) is not int or value < 0 for value in values):
        return False
    return (authorised is True and location_verified is True and trials > 0 and hours_each > 0
            and trials * hours_each <= capacity and cost <= limit)
