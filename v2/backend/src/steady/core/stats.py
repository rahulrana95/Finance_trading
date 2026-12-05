"""Small statistics helpers. Pure."""

import math

Z95 = 1.96


def wilson(hits: int, total: int, z: float = Z95) -> tuple[float, float]:
    """95% range for a success rate (Wilson score interval), in percent."""
    if total == 0:
        return (0.0, 0.0)
    p = hits / total
    denominator = 1 + z * z / total
    centre = p + z * z / (2 * total)
    spread = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return (
        round(100 * (centre - spread) / denominator, 1),
        round(100 * (centre + spread) / denominator, 1),
    )
