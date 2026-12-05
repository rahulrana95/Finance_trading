"""The 95% range for a success rate."""

import pytest

from steady.core.stats import wilson


@pytest.mark.parametrize(
    ("hits", "total", "low", "high"),
    [
        (0, 0, 0.0, 0.0),
        (10, 10, 72.2, 100.0),
        (0, 10, 0.0, 27.8),
        (94, 100, 87.5, 97.2),
        (1, 2, 9.5, 90.5),
    ],
)
def test_wilson_range(hits: int, total: int, low: float, high: float):
    assert list(wilson(hits, total)) == pytest.approx([low, high], abs=0.1)
