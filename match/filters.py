def passes_threshold(score: float, threshold: float = 60.0) -> bool:
    """
    Check if a match score passes the minimum threshold.

    Args:
        score (float): Match score (0 - 100)
        threshold (float): Minimum acceptable score

    Returns:
        bool: True if score >= threshold, else False
    """
    if score is None:
        return False

    return score >= threshold
