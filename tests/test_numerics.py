"""Unit tests for Part C (cellcheck.numerics)."""

import numpy as np
import pytest

from cellcheck.numerics import (
    fit_degradation,
    predict_eol_cycle,
    remaining_useful_life,
    rolling_median,
    zscore_outliers,
)


# Author: Shishir Bashyal
def test_rolling_median_ignores_single_spike():
    """Normal case: one spike (100) does not change the medians."""
    out = rolling_median([5, 5, 100, 5, 5], 3)
    np.testing.assert_allclose(out, [5, 5, 5])


# Author: Shishir Bashyal
def test_rolling_median_window_equals_length():
    """Edge case: window == len(x) gives a single median."""
    out = rolling_median([3, 1, 2], 3)
    assert out.shape == (1,)
    assert out[0] == 2.0


# Author: Shishir Bashyal
@pytest.mark.parametrize("window", [0, -1, 6])
def test_rolling_median_rejects_bad_window(window):
    """Error case: window < 1 or window > len(x) raises ValueError."""
    with pytest.raises(ValueError):
        rolling_median([1, 2, 3, 4, 5], window)


# Author: Shishir Bashyal
def test_zscore_outliers_constant_signal_has_no_outliers():
    """Edge case: std == 0 must return all False, not crash or give NaN."""
    mask = zscore_outliers(np.full(20, 4.2))
    assert mask.dtype == bool
    assert not mask.any()


# Author: Shishir Bashyal
def test_fit_degradation_recovers_known_quadratic():
    """Normal case: fitting noise-free data returns the true coefficients."""
    n = np.arange(0, 600, 5)
    capacity = 4.8 - 0.0008 * n - 1e-6 * n ** 2
    np.testing.assert_allclose(fit_degradation(n, capacity), [-1e-6, -0.0008, 4.8], atol=1e-9)


# Author: Shishir Bashyal
def test_predict_eol_cycle_does_not_modify_input():
    """Edge case: the caller's coefficient array must stay unchanged."""
    coeffs = np.array([-0.001, 5.0])
    predict_eol_cycle(coeffs, 5.0)
    np.testing.assert_array_equal(coeffs, [-0.001, 5.0])


# Author: Shishir Bashyal
def test_predict_eol_cycle_flat_capacity_returns_nan():
    """Edge case: a cell that never fades never reaches end of life."""
    assert np.isnan(predict_eol_cycle([0.0, 5.0], 5.0))


# Author: Shishir Bashyal
def test_remaining_useful_life_lfp_example():
    """Normal case: 3 Ah LFP cell, C(n) = 3 - 0.0002 n, measured to cycle 600.

    EOL: 3 - 0.0002 n = 2.4  ->  n = 3000, so RUL = 3000 - 600 = 2400.
    """
    n = np.arange(0, 601)
    rul = remaining_useful_life(n, 3.0 - 0.0002 * n, 3.0, degree=1)
    assert rul == pytest.approx(2400.0)
