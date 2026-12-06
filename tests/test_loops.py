"""Unit tests for Part B (cellcheck.loops)."""

import pytest

from cellcheck.loops import first_cycle_below


# Author: Shishir Bashyal
def test_first_cycle_below_normal_case():
    """Normal case: 3.95 Ah on a 5 Ah cell is 79 % SOH, first reached at cycle 4."""
    assert first_cycle_below([5.0, 4.6, 4.2, 4.05, 3.95, 3.8], 5.0) == 4


# Author: Shishir Bashyal
def test_first_cycle_below_exactly_at_threshold_is_not_below():
    """Edge case: exactly 80 % (4.0 Ah) is NOT below 80 %; empty list gives None."""
    assert first_cycle_below([5.0, 4.0, 4.0], 5.0) is None
    assert first_cycle_below([], 5.0) is None


# Author: Shishir Bashyal
def test_first_cycle_below_rejects_bad_nominal():
    """Error case: a non-positive nominal capacity raises ValueError."""
    with pytest.raises(ValueError):
        first_cycle_below([5.0, 4.0], 0)
