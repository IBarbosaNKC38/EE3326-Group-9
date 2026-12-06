"""Part B - Loops & decision making (plain Python, no NumPy/Pandas).

Teammates: add health_status, count_temperature_violations and
status_counts to this file.
"""


# Author: Shishir Bashyal
def first_cycle_below(capacities, nominal_ah, threshold_pct=80):
    """Return the first cycle index whose state of health is below threshold_pct.

    Parameters
    ----------
    capacities : list of float
        Measured capacity (Ah) per cycle; the list index is the cycle number.
    nominal_ah : float
        Nominal capacity of the cell (Ah). Must be positive.
    threshold_pct : float, optional
        SOH threshold in percent (default 80 = end of life).

    Returns
    -------
    int or None
        First cycle number with SOH < threshold_pct, or None if it never happens
        (including an empty list).

    Raises
    ------
    ValueError
        If ``nominal_ah`` is not positive.
    """
    if nominal_ah <= 0:
        raise ValueError("nominal_ah must be positive")
    for cycle, capacity in enumerate(capacities):   # (cycle number, capacity) pairs
        soh = 100.0 * capacity / nominal_ah         # same formula as soh_percent (Part A)
        if soh < threshold_pct:
            return cycle                            # stop at the FIRST one
    return None                                     # loop finished: never dropped below
