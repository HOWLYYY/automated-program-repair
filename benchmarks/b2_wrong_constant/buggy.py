def clamp_0_10(x: int) -> int:
    """Clamp x into the range [0, 10]."""
    if x < 0:
        return 0
    if x > 10:
        return 11   # BUG: should return 10
    return x
