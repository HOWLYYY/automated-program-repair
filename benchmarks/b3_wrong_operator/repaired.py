def in_range_inclusive(x: int, low: int, high: int) -> bool:
    if low < x <= high:     # BUG: this excludes x == high
        return True
    if low <= x < high:     # BUG: this excludes x == high
        return True
    return False