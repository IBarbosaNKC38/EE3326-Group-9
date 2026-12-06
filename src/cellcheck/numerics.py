"""Part C - Degradation modelling with NumPy.

Vectorized numerical tools for CellCheck: spike detection helpers
(rolling median, z-score outliers), capacity-fade curve fitting, and
end-of-life / remaining-useful-life prediction.

Numerical Methods Lead: Shishir Bashyal
"""

import numpy as np


def rolling_median(x, window):
    """Return the sliding-window median of x (valid part only).

    Parameters
    ----------
    x : array-like
        1-D sequence of numbers.
    window : int
        Number of points in each window (1 <= window <= len(x)).

    Returns
    -------
    numpy.ndarray
        Median of every window, length ``len(x) - window + 1``.

    Raises
    ------
    ValueError
        If ``window`` is smaller than 1 or larger than ``len(x)``.
    """
    x = np.asarray(x, dtype=float)
    if window < 1 or window > len(x):
        raise ValueError(f"window must be between 1 and {len(x)}, got {window}")
    # One row per window, e.g. [1, 9, 2, 8, 3] with window 3 ->
    # [[1, 9, 2], [9, 2, 8], [2, 8, 3]]
    windows = np.lib.stride_tricks.sliding_window_view(x, window)
    return np.median(windows, axis=1)


def zscore_outliers(x, z=3.0):
    """Return a boolean mask that is True where |x - mean| / std > z.

    Parameters
    ----------
    x : array-like
        1-D sequence of numbers.
    z : float, optional
        Z-score threshold (default 3.0).

    Returns
    -------
    numpy.ndarray of bool
        Same shape as ``x``. All False if the signal is constant (std == 0).
    """
    x = np.asarray(x, dtype=float)
    std = x.std()
    if std == 0:
        # A constant signal has no outliers (and dividing by 0 would give NaN)
        return np.zeros(x.shape, dtype=bool)
    return np.abs(x - x.mean()) / std > z


def fit_degradation(cycles, capacity, degree=2):
    """Fit a polynomial capacity-fade curve C(n).

    Parameters
    ----------
    cycles : array-like
        Cycle numbers n.
    capacity : array-like
        Measured capacity (Ah) at each cycle.
    degree : int, optional
        Polynomial degree (default 2).

    Returns
    -------
    numpy.ndarray
        Polynomial coefficients, highest power first (``np.polyfit`` order).
    """
    return np.polyfit(np.asarray(cycles, dtype=float),
                      np.asarray(capacity, dtype=float), degree)


def predict_eol_cycle(coeffs, nominal_ah, threshold_pct=80):
    """Return the cycle where the fitted capacity reaches threshold_pct % of nominal.

    Solves ``poly(n) = threshold_pct / 100 * nominal_ah`` by moving the target to
    the left side (subtracting it from the constant term) and finding the roots.

    Parameters
    ----------
    coeffs : array-like
        Polynomial coefficients, highest power first.
    nominal_ah : float
        Nominal capacity of the cell (Ah).
    threshold_pct : float, optional
        End-of-life threshold in percent of nominal (default 80).

    Returns
    -------
    float
        Smallest real, positive root, or ``np.nan`` if the curve never
        reaches the threshold.
    """
    p = np.array(coeffs, dtype=float)          # copy: do not change the caller's array
    p[-1] -= nominal_ah * threshold_pct / 100  # poly(n) - target = 0
    roots = np.roots(p)                        # may be complex
    good = roots[np.isclose(roots.imag, 0) & (roots.real > 0)].real
    return float(good.min()) if good.size > 0 else np.nan


def remaining_useful_life(cycles, capacity, nominal_ah, threshold_pct=80, degree=2):
    """Return the number of cycles left before end of life.

    Parameters
    ----------
    cycles : array-like
        Cycle numbers measured so far (the last one is the current cycle).
    capacity : array-like
        Measured capacity (Ah) at each cycle.
    nominal_ah : float
        Nominal capacity of the cell (Ah).
    threshold_pct : float, optional
        End-of-life threshold in percent of nominal (default 80).
    degree : int, optional
        Degree of the fitted polynomial (default 2).

    Returns
    -------
    float
        ``max(0, EOL - last cycle)``, or ``np.nan`` if EOL cannot be predicted.
    """
    cycles = np.asarray(cycles, dtype=float)
    eol = predict_eol_cycle(fit_degradation(cycles, capacity, degree),
                            nominal_ah, threshold_pct)
    if np.isnan(eol):
        return np.nan
    return max(0.0, eol - cycles[-1])  # a cell already past EOL has 0 cycles left
