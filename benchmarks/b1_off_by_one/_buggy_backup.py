def count_evens_upto(n: int) -> int:
    """Return how many even numbers are in [0, n] inclusive."""
    c = 0
    for x in range(n):   # BUG: should include n
        if x % 2 == 0:
            c += 1
    return c
