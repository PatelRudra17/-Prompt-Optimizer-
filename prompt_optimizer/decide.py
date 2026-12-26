"""Step 8: pick the shortest version that passed. Ties go to the safer version A."""


def decide(versions, original_tokens):
    """versions: [(name, final text, tokens)] in safe-first order."""
    shorter = [v for v in versions if v[2] < original_tokens]
    return min(shorter, key=lambda v: v[2]) if shorter else None
