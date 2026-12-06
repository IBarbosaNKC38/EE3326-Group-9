"""Part A: battery helper functions."""


def soh_percent(capacity_ah, nominal_ah):
    """Return the state of health in percent.

    Raises ValueError if nominal_ah is not positive.
    """
    if nominal_ah <= 0:
        raise ValueError("nominal_ah must be positive")
    return 100.0 * capacity_ah / nominal_ah


def c_rate(current_a, capacity_ah):
    """Return the C-rate (current divided by capacity).

    Raises ValueError if capacity_ah is not positive.
    """
    if capacity_ah <= 0:
        raise ValueError("capacity_ah must be positive")
    return current_a / capacity_ah


def energy_wh(capacity_ah, voltage_v):
    """Return the stored energy in watt-hours."""
    return capacity_ah * voltage_v


def charge_time_hours(capacity_ah, current_a, efficiency=0.95):
    """Return the hours needed to charge capacity_ah at current_a.

    Raises ValueError if current_a <= 0 or efficiency is outside (0, 1].
    """
    if current_a <= 0:
        raise ValueError("current_a must be positive")
    if not 0 < efficiency <= 1:
        raise ValueError("efficiency must be greater than 0 and at most 1")
    return capacity_ah / (current_a * efficiency)
