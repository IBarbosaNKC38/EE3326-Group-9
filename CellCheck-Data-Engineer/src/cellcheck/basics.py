"""Data engineer's proposed Part A helper; merge with teammates' helpers."""
def soh_percent(capacity_ah, nominal_ah):
    """Return state of health (%) relative to a positive nominal capacity."""
    if nominal_ah <= 0:
        raise ValueError("nominal capacity must be positive")
    return 100.0 * capacity_ah / nominal_ah
